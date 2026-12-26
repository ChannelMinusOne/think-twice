// Plays games from a text file with a GGUF model. It never lets the model write anything: after every
// step it asks one question, looks at the probabilities of the next token, and forgets the question again.
//
//   play model.gguf games.txt <laps, 0 for a model without them> [games at once] [threads] [check]
//
// In games.txt a line starts with
//   A  the possible answers, separated by |, with spellings of the same answer separated by ~
//   G  a new game and its name
//   T  text the model reads and keeps
//   Q  a number and a question that it reads, answers and forgets
// and \n inside a line is a line break. Every game in a file has to have the same T and Q lines in the same order.
//
// It prints one line for every question: game, number, the log probability of each answer, and the most likely token of all.
#include "llama.h"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <string>
#include <vector>

struct Step { char kind; int n; std::string text; };
struct Game { std::string name; std::vector<Step> steps; };
using Tokens = std::vector<llama_token>;

[[noreturn]] static void fail(const std::string & why) { fprintf(stderr, "error: %s\n", why.c_str()); exit(1); }

static std::string breaks(const std::string & s) {
    std::string o;
    for (size_t i = 0; i < s.size(); i++) {
        if (s[i] == '\\' && i + 1 < s.size() && s[i + 1] == 'n') { o += '\n'; i++; } else o += s[i];
    }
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

struct Table {
    llama_context * ctx;
    llama_batch batch;
    int count = 0;

    void clear() { batch.n_tokens = 0; }
    int add(llama_token token, llama_pos pos, llama_seq_id seq, bool wanted) {
        const int i = batch.n_tokens++;
        batch.token[i] = token; batch.pos[i] = pos; batch.n_seq_id[i] = 1; batch.seq_id[i][0] = seq; batch.logits[i] = wanted;
        return i;
    }
    void run() {
        if (!batch.n_tokens) return;
        const int r = llama_decode(ctx, batch);
        if (r) fail("llama_decode returned " + std::to_string(r));
        count += batch.n_tokens;
    }
};

struct Look { std::vector<double> answers; llama_token top; double top_p; };

static Look look(const float * logits, int n_vocab, const std::vector<Tokens> & answers) {
    int top = 0;
    for (int i = 1; i < n_vocab; i++) if (logits[i] > logits[top]) top = i;
    double all = 0;
    for (int i = 0; i < n_vocab; i++) all += exp((double) logits[i] - logits[top]);
    Look o; o.top = top; o.top_p = -log(all);
    for (const auto & spellings : answers) {
        double p = 0;
        for (llama_token t : spellings) p += exp((double) logits[t] - logits[top]);
        o.answers.push_back(log(p / all));
    }
    return o;
}

int main(int argc, char ** argv) {
    if (argc < 4) fail("play model.gguf games.txt laps [games at once] [threads] [check]");
    const int laps = atoi(argv[3]), many = argc > 4 ? atoi(argv[4]) : 8, threads = argc > 5 ? atoi(argv[5]) : 4;
    const bool check = argc > 6;

    std::vector<Game> games;
    std::vector<std::vector<std::string>> spellings;
    std::ifstream in(argv[2]);
    for (std::string line; std::getline(in, line);) {
        if (line.size() < 3) continue;
        const std::string rest = line.substr(2);
        if (line[0] == 'A') { for (auto & a : split(rest, '|')) spellings.push_back(split(a, '~')); }
        else if (line[0] == 'G') games.push_back({rest, {}});
        else if (line[0] == 'T') games.back().steps.push_back({'T', 0, breaks(rest)});
        else if (line[0] == 'Q') { const size_t s = rest.find(' '); games.back().steps.push_back({'Q', atoi(rest.c_str()), breaks(rest.substr(s + 1))}); }
        else fail("strange line: " + line);
    }
    if (games.empty()) fail("no games");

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

    std::vector<Tokens> answers;
    for (auto & a : spellings) {
        Tokens ids;
        for (auto & s : a) {
            const Tokens t = tokenize(vocab, breaks(s));
            if (t.size() != 1) { fprintf(stderr, "note: \"%s\" is %zu tokens, left out\n", s.c_str(), t.size()); continue; }
            ids.push_back(t[0]);
        }
        if (ids.empty()) fail("an answer has no single-token spelling");
        answers.push_back(ids);
    }

    size_t longest = 0;
    for (auto & g : games) { size_t n = 8; for (auto & s : g.steps) n += tokenize(vocab, s.text).size() + 1; longest = std::max(longest, n); }
    llama_context_params cp = llama_context_default_params();
    cp.n_ctx = (uint32_t) (longest * many + 64 * many); cp.n_batch = cp.n_ctx; cp.n_ubatch = 1024;
    cp.n_seq_max = 2 * many; cp.n_threads = cp.n_threads_batch = threads; cp.kv_unified = true;
    llama_context * ctx = llama_init_from_model(model, cp);
    if (!ctx) fail("cannot make a context");
    llama_memory_t mem = llama_get_memory(ctx);
    Table table{ctx, llama_batch_init(cp.n_ctx, 0, 1)};
    const bool bos = llama_vocab_get_add_bos(vocab);
    fprintf(stderr, "%zu games, %d laps, %d at once, %d threads, longest game %zu tokens, starts with BOS: %s\n", games.size(), laps, many, threads, longest, bos ? "yes" : "no");

    const auto start = std::chrono::steady_clock::now();
    double worst = 0, sum = 0; int compared = 0, flips = 0;
    for (size_t from = 0; from < games.size(); from += many) {
        const int n = (int) std::min(games.size() - from, (size_t) many);
        llama_memory_clear(mem, true);
        std::vector<llama_pos> pos(n, 0);
        std::vector<Tokens> tape(n);
        struct Asked { int game; int n; std::string text; Look look; };
        std::vector<Asked> asked;
        for (size_t s = 0; s < games[from].steps.size(); s++) {
            const bool question = games[from].steps[s].kind == 'Q';
            table.clear();
            std::vector<int> last(n);
            for (int g = 0; g < n; g++) {
                const Step & step = games[from + g].steps[s];
                Tokens t = tokenize(vocab, step.text);
                if (!pos[g] && bos) t.insert(t.begin(), llama_vocab_bos(vocab));
                if (question) llama_memory_seq_cp(mem, g, many + g, -1, -1);
                for (size_t i = 0; i < t.size(); i++) last[g] = table.add(t[i], pos[g] + (llama_pos) i, question ? many + g : g, question && i + 1 == t.size());
                if (!question) { pos[g] += (llama_pos) t.size(); tape[g].insert(tape[g].end(), t.begin(), t.end()); }
            }
            table.run();
            if (!question) continue;
            for (int g = 0; g < n; g++) {
                const Step & step = games[from + g].steps[s];
                const Look l = look(llama_get_logits_ith(ctx, last[g]), n_vocab, answers);
                char piece[64]; const int k = llama_token_to_piece(vocab, l.top, piece, sizeof piece - 1, 0, true); piece[k > 0 ? k : 0] = 0;
                std::string shown; for (const char * c = piece; *c; c++) shown += *c == '\n' ? std::string("\\n") : *c == '\t' ? std::string("\\t") : std::string(1, *c);
                printf("%s\t%d", games[from + g].name.c_str(), step.n);
                for (double p : l.answers) printf("\t%.4f", p);
                printf("\t%s\t%.4f\n", shown.c_str(), l.top_p);
                if (check) asked.push_back({g, step.n, step.text, l});
                llama_memory_seq_rm(mem, many + g, -1, -1);
            }
        }
        if (check) { // the same questions once more, each from the first token on and in one piece
            for (auto & a : asked) {
                std::string text;
                for (const auto & s : games[from + a.game].steps) { if (s.kind == 'T') text += s.text; else if (s.n == a.n) { text += s.text; break; } }
                Tokens t = tokenize(vocab, text);
                if (bos) t.insert(t.begin(), llama_vocab_bos(vocab));
                llama_memory_clear(mem, true); table.clear(); int last = 0;
                for (size_t i = 0; i < t.size(); i++) last = table.add(t[i], (llama_pos) i, 0, i + 1 == t.size());
                table.run();
                const Look l = look(llama_get_logits_ith(ctx, last), n_vocab, answers);
                double off = 0;
                for (size_t i = 0; i < l.answers.size(); i++) off = std::max(off, fabs(exp(l.answers[i]) - exp(a.look.answers[i])));
                const auto best = [](const Look & x) { return std::max_element(x.answers.begin(), x.answers.end()) - x.answers.begin(); };
                flips += best(l) != best(a.look); worst = std::max(worst, off); sum += off; compared++;
            }
        }
        fflush(stdout);
        const double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
        fprintf(stderr, "%zu of %zu games, %d tokens, %.0f s, %.1f tokens/s\n", from + n, games.size(), table.count, sec, table.count / sec);
    }
    if (check) fprintf(stderr, "check: %d questions asked again from scratch, the probability of an answer was off by %.4f on average and %.4f at most, %d answers changed\n", compared, sum / compared, worst, flips);
    return 0;
}
