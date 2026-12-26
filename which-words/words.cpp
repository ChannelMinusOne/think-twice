// How likely does a GGUF model find every token of a text?
//
//   words model.gguf text.txt <laps> [tokens at once] [threads]
//
// The text is read in pieces of 1024 tokens. The first 256 of a piece are only there to be read, the others are measured.
// It prints one line per measured token: piece, place, token, its text, the log probability it got (base 2),
// and how sure the model was: the log probability of its favourite, and the entropy in bits.
#include "llama.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

[[noreturn]] static void fail(const std::string & why) { fprintf(stderr, "error: %s\n", why.c_str()); exit(1); }

static std::string flat(const std::string & s) {
    std::string o;
    for (char c : s) o += c == '\n' ? std::string("\\n") : c == '\t' ? std::string("\\t") : c == '\r' ? std::string("\\r") : std::string(1, c);
    return o;
}

int main(int argc, char ** argv) {
    if (argc < 4) fail("words model.gguf text.txt laps [tokens at once] [threads]");
    const int laps = atoi(argv[3]), ubatch = argc > 4 ? atoi(argv[4]) : 512, threads = argc > 5 ? atoi(argv[5]) : 4;
    const int piece = 1024, read = 256;
    llama_log_set([](ggml_log_level level, const char * text, void *) { if (level == GGML_LOG_LEVEL_ERROR) fputs(text, stderr); }, nullptr);
    llama_backend_init();
    llama_model_params mp = llama_model_default_params();
    std::vector<llama_model_kv_override> set(3);
    memset(set.data(), 0, set.size() * sizeof(set[0]));
    set[0].tag = LLAMA_KV_OVERRIDE_TYPE_INT; strcpy(set[0].key, "dory2.num_loops"); set[0].val_i64 = laps;
    set[1].tag = LLAMA_KV_OVERRIDE_TYPE_STR; strcpy(set[1].key, "dory2.recurrent_kv_cache_mode"); strcpy(set[1].val_str, "per_loop");
    mp.kv_overrides = set.data();
    llama_model * model = llama_model_load_from_file(argv[1], mp);
    if (!model) fail("cannot load the model");
    const llama_vocab * vocab = llama_model_get_vocab(model);
    const int n_vocab = llama_vocab_n_tokens(vocab);

    std::ifstream in(argv[2], std::ios::binary);
    std::stringstream all; all << in.rdbuf();
    const std::string text = all.str();
    if (text.empty()) fail("no text");
    std::vector<llama_token> t(text.size() + 8);
    const int n = llama_tokenize(vocab, text.data(), (int) text.size(), t.data(), (int) t.size(), llama_vocab_get_add_bos(vocab), false);
    if (n < 0) fail("cannot tokenize");
    t.resize(n);

    llama_context_params cp = llama_context_default_params();
    cp.n_ctx = piece + 64; cp.n_batch = piece; cp.n_ubatch = ubatch; cp.n_seq_max = 1; cp.n_threads = cp.n_threads_batch = threads;
    llama_context * ctx = llama_init_from_model(model, cp);
    if (!ctx) fail("cannot make a context");
    llama_batch batch = llama_batch_init(piece, 0, 1);
    fprintf(stderr, "%d tokens, %d laps\n", n, laps);
    for (int from = 0, p = 0; from + read + 2 <= n; from += piece - read, p++) {
        const int m = std::min(piece, n - from);
        llama_memory_clear(llama_get_memory(ctx), true);
        batch.n_tokens = m;
        for (int i = 0; i < m; i++) { batch.token[i] = t[from + i]; batch.pos[i] = i; batch.n_seq_id[i] = 1; batch.seq_id[i][0] = 0; batch.logits[i] = i + 1 >= read && i + 1 < m; }
        if (const int r = llama_decode(ctx, batch)) fail("llama_decode returned " + std::to_string(r));
        for (int i = read - 1; i + 1 < m; i++) {
            const float * l = llama_get_logits_ith(ctx, i);
            float top = l[0]; for (int k = 1; k < n_vocab; k++) top = std::max(top, l[k]);
            double sum = 0, mean = 0; for (int k = 0; k < n_vocab; k++) { const double w = exp((double) l[k] - top); sum += w; mean += w * ((double) l[k] - top); }
            const llama_token next = t[from + i + 1];
            char s[256]; const int k = llama_token_to_piece(vocab, next, s, sizeof s, 0, true);
            printf("%d\t%d\t%d\t%s\t%.4f\t%.4f\t%.4f\n", p, from + i + 1, next, flat(std::string(s, k > 0 ? k : 0)).c_str(),
                   ((double) l[next] - top - log(sum)) / log(2.0), -log(sum) / log(2.0), (log(sum) - mean / sum) / log(2.0));
        }
        fflush(stdout);
        fprintf(stderr, "piece %d\n", p);
    }
    return 0;
}
