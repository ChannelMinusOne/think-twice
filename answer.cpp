// Lets a GGUF model answer questions, always with its most likely next token, and measures how likely some given answers are.
//
//   answer model.gguf questions.tsv <laps, 0 for a model without them> [longest answer] [at once] [threads] [temperature] [top p] [seed]
//
// With a temperature above 0 it draws the next token instead. The draw depends only on the seed and the question's place in the file.
// questions.tsv: name, prompt, then any number of answers to measure, separated by tabs. \n inside a field is a line break.
// It prints: name, the answer it wrote, the log probability of that answer, and the log probability of each given answer
// (each one with the end of the turn behind it).
#include "llama.h"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <random>
#include <string>
#include <vector>

using Tokens = std::vector<llama_token>;

[[noreturn]] static void fail(const std::string & why) { fprintf(stderr, "error: %s\n", why.c_str()); exit(1); }

static std::string breaks(const std::string & s) {
    std::string o;
    for (size_t i = 0; i < s.size(); i++) { if (s[i] == '\\' && i + 1 < s.size() && s[i + 1] == 'n') { o += '\n'; i++; } else o += s[i]; }
    return o;
}
static std::string flat(const std::string & s) {
    std::string o;
    for (char c : s) o += c == '\n' ? std::string("\\n") : c == '\t' ? std::string("\\t") : c == '\r' ? std::string("\\r") : std::string(1, c);
    return o;
}
static std::vector<std::string> split(const std::string & s, char by) {
    std::vector<std::string> o(1);
    for (char c : s) { if (c == by) o.emplace_back(); else o.back() += c; }
    return o;
}
static Tokens tokenize(const llama_vocab * vocab, const std::string & s) {
    Tokens t(s.size() + 8);
    const int n = llama_tokenize(vocab, s.data(), (int) s.size(), t.data(), (int) t.size(), false, true);
    if (n < 0) fail("cannot tokenize");
    t.resize(n);
    return t;
}
static double log_p(const float * logits, int n_vocab, llama_token t) {
    float top = logits[0]; for (int i = 1; i < n_vocab; i++) top = std::max(top, logits[i]);
    double all = 0; for (int i = 0; i < n_vocab; i++) all += exp((double) logits[i] - top);
    return (double) logits[t] - top - log(all);
}

int main(int argc, char ** argv) {
    if (argc < 4) fail("answer model.gguf questions.tsv laps [longest answer] [at once] [threads] [temperature] [top p] [seed]");
    const int laps = atoi(argv[3]), longest = argc > 4 ? atoi(argv[4]) : 24, many = argc > 5 ? atoi(argv[5]) : 8, threads = argc > 6 ? atoi(argv[6]) : 4;
    const double temperature = argc > 7 ? atof(argv[7]) : 0, top_p = argc > 8 ? atof(argv[8]) : 1; const uint64_t seed = argc > 9 ? strtoull(argv[9], nullptr, 10) : 1;

    llama_log_set([](ggml_log_level level, const char * text, void *) { if (level == GGML_LOG_LEVEL_ERROR) fputs(text, stderr); }, nullptr);
    llama_backend_init();
    llama_model_params mp = llama_model_default_params();
    std::vector<llama_model_kv_override> set(3);
    memset(set.data(), 0, set.size() * sizeof(set[0]));
    if (laps) {
        set[0].tag = LLAMA_KV_OVERRIDE_TYPE_INT; strcpy(set[0].key, "dory2.num_loops"); set[0].val_i64 = laps;
        set[1].tag = LLAMA_KV_OVERRIDE_TYPE_STR; strcpy(set[1].key, "dory2.recurrent_kv_cache_mode"); strcpy(set[1].val_str, "per_loop");
        mp.kv_overrides = set.data();
    }
    llama_model * model = llama_model_load_from_file(argv[1], mp);
    if (!model) fail("cannot load the model");
    const llama_vocab * vocab = llama_model_get_vocab(model);
    const int n_vocab = llama_vocab_n_tokens(vocab);
    const Tokens end = tokenize(vocab, "<|im_end|>");
    if (end.size() != 1) fail("no end of turn token");

    struct Question { std::string name; Tokens prompt; std::vector<Tokens> given; };
    std::vector<Question> all;
    std::ifstream in(argv[2]);
    size_t most = 0;
    for (std::string line; std::getline(in, line);) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) continue;
        const auto f = split(line, '\t');
        if (f.size() < 2) fail("strange line: " + line);
        Question q{f[0], tokenize(vocab, breaks(f[1])), {}};
        if (llama_vocab_get_add_bos(vocab)) q.prompt.insert(q.prompt.begin(), llama_vocab_bos(vocab));
        for (size_t i = 2; i < f.size(); i++) { Tokens t = tokenize(vocab, breaks(f[i])); t.push_back(end[0]); q.given.push_back(t); }
        most = std::max(most, q.prompt.size());
        all.push_back(q);
    }
    if (all.empty()) fail("no questions");

    llama_context_params cp = llama_context_default_params();
    cp.n_ctx = (uint32_t) ((most + longest + 32) * many + 512); cp.n_batch = cp.n_ctx; cp.n_ubatch = 1024;
    cp.n_seq_max = 2 * many; cp.n_threads = cp.n_threads_batch = threads; cp.kv_unified = true;
    llama_context * ctx = llama_init_from_model(model, cp);
    if (!ctx) fail("cannot make a context");
    llama_memory_t mem = llama_get_memory(ctx);
    llama_batch batch = llama_batch_init(cp.n_ctx, 0, 1);
    int count = 0;
    const auto add = [&](llama_token token, llama_pos pos, llama_seq_id seq, bool wanted) {
        const int i = batch.n_tokens++;
        batch.token[i] = token; batch.pos[i] = pos; batch.n_seq_id[i] = 1; batch.seq_id[i][0] = seq; batch.logits[i] = wanted;
        return i;
    };
    const auto run = [&]() { const int r = llama_decode(ctx, batch); if (r) fail("llama_decode returned " + std::to_string(r)); count += batch.n_tokens; };
    fprintf(stderr, "%zu questions, %d laps, %d at once, %d threads, longest prompt %zu tokens\n", all.size(), laps, many, threads, most);

    const auto start = std::chrono::steady_clock::now();
    for (size_t from = 0; from < all.size(); from += many) {
        const int n = (int) std::min(all.size() - from, (size_t) many);
        llama_memory_clear(mem, true);
        batch.n_tokens = 0;
        std::vector<int> at(n);
        for (int g = 0; g < n; g++) { const Tokens & p = all[from + g].prompt; for (size_t i = 0; i < p.size(); i++) at[g] = add(p[i], (llama_pos) i, g, i + 1 == p.size()); }
        run();
        std::vector<std::vector<float>> first(n);
        for (int g = 0; g < n; g++) { const float * l = llama_get_logits_ith(ctx, at[g]); first[g].assign(l, l + n_vocab); }

        // the given answers, one after the other, each from a copy of the state after the question
        size_t most_given = 0;
        for (int g = 0; g < n; g++) most_given = std::max(most_given, all[from + g].given.size());
        std::vector<std::vector<double>> p(n);
        for (size_t a = 0; a < most_given; a++) {
            batch.n_tokens = 0;
            std::vector<std::vector<int>> places(n);
            for (int g = 0; g < n; g++) {
                const Question & q = all[from + g];
                if (a >= q.given.size()) continue;
                llama_memory_seq_cp(mem, g, many + g, -1, -1);
                for (size_t i = 0; i + 1 < q.given[a].size(); i++) places[g].push_back(add(q.given[a][i], (llama_pos) (q.prompt.size() + i), many + g, true));
            }
            if (batch.n_tokens) run();
            for (int g = 0; g < n; g++) {
                const Question & q = all[from + g];
                if (a >= q.given.size()) continue;
                double s = log_p(first[g].data(), n_vocab, q.given[a][0]);
                for (size_t i = 0; i < places[g].size(); i++) s += log_p(llama_get_logits_ith(ctx, places[g][i]), n_vocab, q.given[a][i + 1]);
                p[g].push_back(s);
                llama_memory_seq_rm(mem, many + g, -1, -1);
            }
        }

        // its own answer
        std::vector<std::string> text(n);
        std::vector<double> own(n, 0);
        std::vector<bool> done(n, false);
        std::vector<llama_token> next(n);
        std::vector<std::mt19937_64> dice;
        for (int g = 0; g < n; g++) dice.emplace_back(seed * 1000003 + from + g);
        const auto choose = [&](int g, const float * l) {
            llama_token t = 0; for (int i = 1; i < n_vocab; i++) if (l[i] > l[t]) t = i;
            if (temperature > 0) {
                const float best = l[t]; double all = 0, sum = 0;
                std::vector<std::pair<double, llama_token>> likely;
                for (int i = 0; i < n_vocab; i++) { const double w = exp((l[i] - best) / temperature); all += w; if (w > 1e-7) likely.push_back({w, i}); }
                std::sort(likely.begin(), likely.end(), [](const auto & a, const auto & b) { return a.first > b.first || (a.first == b.first && a.second < b.second); });
                size_t keep = 0; while (keep < likely.size() && sum < top_p * all) sum += likely[keep++].first;
                double x = (dice[g]() >> 11) * (1.0 / 9007199254740992.0) * sum;
                for (size_t i = 0; i < keep; i++) { t = likely[i].second; x -= likely[i].first; if (x < 0) break; }
            }
            own[g] += log_p(l, n_vocab, t); next[g] = t;
            if (t == end[0] || llama_vocab_is_eog(vocab, t)) { done[g] = true; return; }
            char piece[256]; const int k = llama_token_to_piece(vocab, t, piece, sizeof piece, 0, true);
            if (k > 0) text[g].append(piece, k);
        };
        for (int g = 0; g < n; g++) choose(g, first[g].data());
        for (int step = 0; step + 1 < longest; step++) {
            batch.n_tokens = 0;
            std::vector<int> place(n, -1);
            for (int g = 0; g < n; g++) if (!done[g]) place[g] = add(next[g], (llama_pos) (all[from + g].prompt.size() + step), g, true);
            if (!batch.n_tokens) break;
            run();
            for (int g = 0; g < n; g++) if (place[g] >= 0) choose(g, llama_get_logits_ith(ctx, place[g]));
        }
        for (int g = 0; g < n; g++) {
            printf("%s\t%s%s\t%.4f", all[from + g].name.c_str(), flat(text[g]).c_str(), done[g] ? "" : " [cut]", own[g]);
            for (double x : p[g]) printf("\t%.4f", x);
            printf("\n");
        }
        fflush(stdout);
        const double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
        fprintf(stderr, "%zu of %zu questions, %d tokens, %.0f s, %.1f tokens/s\n", from + n, all.size(), count, sec, count / sec);
    }
    return 0;
}
