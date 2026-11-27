// Best-first AC search modulo Aut(F2) with a broad terminal test.
//
// States are pairs of cyclic words (relators up to rotation and inversion), reduced by greedy
// Whitehead moves.  A step replaces one relator by the cyclic reduction of u*v, where u, v are
// signed rotations of the two relators.  Automorphisms and AC-moves preserve AC-triviality
// (Lemmas 2.1-2.2 of the manuscript), so reaching a terminal state proves the start AC-trivial.
//
// Terminal states (each is AC-trivial):
//   short     total cyclic length <= 12 after common basis reduction  [MM03]
//   primitive a relator is primitive                                   (Lemma 2.3)
//   BS12      a relator is, after a basis change, the BS(1,2) relator   (Theorem 3.6, n = 1)
//   k1        a relator is the BS(m,m+1) relator, the other has x-length 1 (Theorem 3.6)
//   k3        ... the other lies in a proved class with x-length 3 (Thms 4.2, 4.4, 4.6, paths)
//   k5        ... the other lies in one of the two proved classes with x-length 5 (paths)
//   power     a relator is x^-2 y^d x y^-d (d>=2) and the other passes the exact local test
//
// Usage: acs2 R0 R1 [maxlen] [budget_pops] [slack] [classes_file] [max_seconds]
// Letters: x, y, X = x^-1, Y = y^-1.
#include <bits/stdc++.h>
using namespace std;
typedef string W;
typedef __int128 i128;

static inline char inv(char c) {
    switch (c) { case 'x': return 'X'; case 'X': return 'x'; case 'y': return 'Y'; default: return 'y'; }
}
static W red(const W &w) {
    W o; o.reserve(w.size());
    for (char c : w) { if (!o.empty() && o.back() == inv(c)) o.pop_back(); else o.push_back(c); }
    return o;
}
static W cyc(const W &w0) {
    W w = red(w0); size_t i = 0, j = w.size();
    while (j - i > 1 && w[i] == inv(w[j - 1])) { i++; j--; }
    return w.substr(i, j - i);
}
static W winv(const W &w) { W o(w.rbegin(), w.rend()); for (auto &c : o) c = inv(c); return o; }
static int minrot(const W &s) {  // index of the least rotation, O(n)
    int n = s.size(), i = 0, j = 1, k = 0;
    while (i < n && j < n && k < n) {
        char a = s[(i + k) % n], b = s[(j + k) % n];
        if (a == b) { k++; continue; }
        if (a > b) i += k + 1; else j += k + 1;
        if (i == j) j++;
        k = 0;
    }
    return min(i, j);
}
static W rot(const W &s, int i) { return s.substr(i) + s.substr(0, i); }
static W canon(const W &w) {  // least rotation of w or w^-1
    if (w.empty()) return w;
    W a = rot(w, minrot(w)); W v = winv(w); W b = rot(v, minrot(v));
    return a < b ? a : b;
}
struct Map { W im[4]; };  // images of x, X, y, Y
static inline int li(char c) { return c == 'x' ? 0 : c == 'X' ? 1 : c == 'y' ? 2 : 3; }
static Map mk(const W &ix, const W &iy) { Map m; m.im[0] = ix; m.im[1] = winv(ix); m.im[2] = iy; m.im[3] = winv(iy); return m; }
static W app(const Map &m, const W &w) { W o; o.reserve(w.size() * 2); for (char c : w) o += m.im[li(c)]; return cyc(o); }
static vector<Map> TR, SG;
static void init_maps() {
    TR = {mk("xy", "y"), mk("xY", "y"), mk("x", "yx"), mk("x", "yX")};
    SG = {mk("x", "y"), mk("X", "y"), mk("x", "Y"), mk("X", "Y"), mk("y", "x"), mk("Y", "x"), mk("y", "X"), mk("Y", "X")};
}
static pair<W, W> wh_pair(W a, W b) {
    size_t L = a.size() + b.size();
    for (bool imp = true; imp;) {
        imp = false;
        for (auto &m : TR) {
            W u = app(m, a), v = app(m, b);
            if (u.size() + v.size() < L) { a = u; b = v; L = a.size() + b.size(); imp = true; break; }
        }
    }
    return {a, b};
}
static W key_of(const W &a, const W &b) {  // canonical modulo signed permutations, rotation, inversion, order
    W best; bool first = true;
    for (auto &m : SG) {
        W u = canon(app(m, a)), v = canon(app(m, b));
        if (v < u) swap(u, v);
        W k = u + "|" + v;
        if (first || k < best) { best = k; first = false; }
    }
    return best;
}
static int xexp(const W &w);
static int yexp(const W &w);
static W pw(char c, int k) { return k >= 0 ? W(k, c) : W(-k, inv(c)); }
static int quot(int a, int b) { return abs(a) / abs(b) * ((a > 0) == (b > 0) ? 1 : -1); }
static bool USE_BASIS_KEY = false;
static bool USE_MACRO = false;
// Exact key modulo common automorphisms (Proposition 6.1): normalise the exponent matrix to I.
static W basis_key(W a, W b) {
    int p = xexp(a), c = yexp(a);
    while (p && c) {
        Map m = abs(p) >= abs(c) ? mk("x", "y" + pw('x', -quot(p, c))) : mk("x" + pw('y', -quot(c, p)), "y");
        a = app(m, a); b = app(m, b); p = xexp(a); c = yexp(a);
    }
    if (p == 0) { Map m = mk("y", "x"); a = app(m, a); b = app(m, b); }
    if (xexp(a) < 0) { Map m = mk("X", "y"); a = app(m, a); b = app(m, b); }
    int bx = xexp(b), by = yexp(b);
    { Map m = mk("x", W(1, by > 0 ? 'y' : 'Y') + pw('x', -bx * by)); a = app(m, a); b = app(m, b); }
    if (xexp(a) != 1 || yexp(a) != 0 || xexp(b) != 0 || yexp(b) != 1) { fprintf(stderr, "basis_key failed\n"); exit(3); }
    return key_of(a, b);
}
static int xexp(const W &w) { int s = 0; for (char c : w) s += c == 'x' ? 1 : c == 'X' ? -1 : 0; return s; }
static int yexp(const W &w) { int s = 0; for (char c : w) s += c == 'y' ? 1 : c == 'Y' ? -1 : 0; return s; }

// ---- recognition of standard relators after a basis change -----------------------------
static unordered_map<W, pair<char, int>> STD;  // canon word -> ('B', m) or ('P', d)
static void init_std() {
    for (int m = 1; m <= 60; m++) STD[canon("X" + W(m, 'y') + "x" + W(m + 1, 'Y'))] = {'B', m};
    for (int d = 2; d <= 60; d++) STD[canon("XX" + W(d, 'y') + "x" + W(d, 'Y'))] = {'P', d};
}
// minimise one word alone; return minimal word and the maps applied in order
static W wh_single(W w, vector<int> &used) {
    for (bool imp = true; imp;) {
        imp = false;
        for (int t = 0; t < 4; t++) {
            W u = app(TR[t], w);
            if (u.size() < w.size()) { w = u; used.push_back(t); imp = true; break; }
        }
    }
    return w;
}

// ---- class tests -----------------------------------------------------------------------
static set<array<int, 3>> K3;
static set<array<int, 5>> K5;
static bool k3_theorem(int n, int a, int b) {
    // Theorems 4.2, 4.4 and 4.6 (divisibility criteria) for R(n,a,b) or its sigma-image.
    for (int s = 0; s < 2; s++) {
        int al = s ? n - a : a, be = s ? n + 1 - b : b;
        if (al == 1 && be == n) return true;
        if (al == n / 2 && be == (n + 1) / 2) return true;
        if (al + be == n + 1 && (n % al == 0 || (n + 1) % al == 0)) return true;
        if (n % 2 == 0 && al == n / 2 && ((n / 2) % be == 0 || (n / 2 + 1) % be == 0)) return true;
        if (n % 2 == 1 && be == (n + 1) / 2 && (be % al == 0 || (be - 1) % al == 0)) return true;
    }
    return false;
}
static long long md(long long a, long long m) { a %= m; return a < 0 ? a + m : a; }
static int fdiv(int a, int b) { int q = a / b; if ((a % b != 0) && ((a < 0) != (b < 0))) q--; return q; }
// cyclic Britton reduction in BS(n,n+1) = <x,y | x^-1 y^n x = y^(n+1)> of a word with x-exponent -1
static bool britton(const W &w, int n, vector<int> &e, vector<long long> &a) {
    e.clear(); a.clear();
    long long lead = 0;  // y-exponent before the first x
    for (char c : w) {
        if (c == 'y' || c == 'Y') {
            long long d = c == 'y' ? 1 : -1;
            if (e.empty()) lead += d; else a.back() += d;
            continue;
        }
        int s = c == 'x' ? 1 : -1;
        if (!e.empty() && e.back() == -s) {
            long long t = a.back();
            // x^-1 y^t x (s=+1, previous -1) is a pinch when n | t; x y^t x^-1 when (n+1) | t
            if (s == 1 && t % n == 0) {
                long long r = t / n * (n + 1);
                e.pop_back(); a.pop_back();
                if (e.empty()) lead += r; else a.back() += r;
                continue;
            }
            if (s == -1 && t % (n + 1) == 0) {
                long long r = t / (n + 1) * n;
                e.pop_back(); a.pop_back();
                if (e.empty()) lead += r; else a.back() += r;
                continue;
            }
        }
        e.push_back(s); a.push_back(0);
        if (llabs(a.size() ? a.back() : 0) > (1LL << 50)) return false;
    }
    if (e.empty()) return false;
    a.back() += lead;  // conjugate the leading power of y to the end
    // cyclic pinches at the wrap
    while (e.size() >= 2 && e.back() == -e.front()) {
        long long t = a.back();
        int s = e.front();
        long long r;
        if (s == 1 && t % n == 0) r = t / n * (n + 1);
        else if (s == -1 && t % (n + 1) == 0) r = t / (n + 1) * n;
        else break;
        // x^{e_k} y^t x^{e_1} -> y^r ; merge into a_{k-1} together with a_1
        long long a1 = a.front();
        e.pop_back(); a.pop_back();
        e.erase(e.begin()); a.erase(a.begin());
        if (e.empty()) return false;
        a.back() += r + a1;
    }
    return true;
}
static string ms_win(const W &other0, int n) {
    W o = other0;
    int xe = xexp(o);
    if (xe == 1) o = winv(o); else if (xe != -1) return "";
    if (n == 1) return "BS12";
    vector<int> e; vector<long long> a;
    if (!britton(o, n, e, a)) return "";
    int k = e.size();
    if (k == 1) return "k1";
    if (k == 3) {
        int i = 0; while (e[i] != 1) i++;  // rotate so that the +1 is third
        int s = (i + 1) % 3;              // start index
        long long a2 = a[(s + 1) % 3], a3 = a[(s + 2) % 3];
        int al = md(a2, n), be = md(a3, n + 1);
        if (k3_theorem(n, al, be) || K3.count({n, al, be})) return "k3(" + to_string(n) + "," + to_string(al) + "," + to_string(be) + ")";
        return "";
    }
    if (k == 5) {
        for (int s = 0; s < 5; s++) {
            int p[5]; for (int j = 0; j < 5; j++) p[j] = e[(s + j) % 5];
            if (p[0] == -1 && p[1] == -1 && p[2] == 1 && p[3] == -1 && p[4] == 1) {
                array<int, 5> t = {n, (int)md(a[(s + 1) % 5], n), (int)md(a[(s + 2) % 5], n + 1),
                                   (int)md(a[(s + 3) % 5], n), (int)md(a[(s + 4) % 5], n + 1)};
                if (K5.count(t)) return "k5";
            }
        }
    }
    return "";
}
// exact local test in <x,y | y^d x y^-d = x^2> (Proposition 4.7); exponents in Z[1/2] scaled globally
// Twisted cyclic reduction in H_d = <x,y | y^d x y^-d = x^2> (Proposition 4.7).  Syllables are
// (factor r in [0,d), value v / 2^sc) with x_r^(value); the result is conjugate in H_d to w.
static bool power_reduce(const W &w, int d, deque<pair<int, i128>> &f, int &sc, int &eps) {
    eps = yexp(w);
    if (eps != 1 && eps != -1) return false;
    sc = 40;
    f.clear();
    int h = 0;
    for (char c : w) {
        if (c == 'y') { h++; continue; }
        if (c == 'Y') { h--; continue; }
        int q = fdiv(h, d), r = h - q * d;
        if (q + sc < 0 || q + sc > 90) return false;
        i128 v = ((i128)1) << (q + sc);
        if (c == 'X') v = -v;
        if (!f.empty() && f.back().first == r) { v += f.back().second; f.pop_back(); }
        if (v != 0) f.push_back({r, v});
    }
    int guard = 0;
    while (f.size() > 1 && md(f.front().first + eps, d) == f.back().first) {
        auto [r, v] = f.front(); f.pop_front();
        int q = fdiv(r + eps, d);  // x_d = x_0^2 and x_{-1} = x_{d-1}^(1/2)
        if (q == 1) v *= 2;
        else if (q == -1) {
            if (v % 2 != 0) {  // refine the scale: same values, one more binary digit
                for (auto &p : f) p.second *= 2;
                v *= 2; sc++;
                if (sc > 110) return false;
            }
            v /= 2;
        }
        int fr = f.back().first;
        i128 t = v + f.back().second; f.pop_back();
        if (t != 0) f.push_back({fr, t});
        if (++guard > 1000) return false;
    }
    return true;
}
static bool power_win(const W &w, int d) {
    deque<pair<int, i128>> f; int sc, eps;
    if (!power_reduce(w, d, f, sc, eps)) return false;
    return f.size() <= 1;
}
// Shortest word (over a few height choices per syllable) for the reduced element; "" if none.
static W power_normal_word(const deque<pair<int, i128>> &f, int sc, int d, int eps) {
    int L = f.size();
    if (L < 2) return "";
    vector<vector<pair<long long, long long>>> ch(L);  // (height, exponent)
    for (int i = 0; i < L; i++) {
        i128 v = f[i].second; int z = 0;
        while (v % 2 == 0) { v /= 2; z++; }
        if (v > 64 || v < -64) return "";
        long long m = (long long)v; int k = z - sc;
        for (int j = k; j >= k - 6; j--) {
            long long t = m * (1LL << (k - j));
            if (llabs(t) > 64) break;
            ch[i].push_back({(long long)f[i].first + (long long)j * d, t});
        }
    }
    long long best = LLONG_MAX; vector<int> bestc;
    for (size_t c0 = 0; c0 < ch[0].size(); c0++) {
        vector<vector<long long>> dp(L); vector<vector<int>> from(L);
        dp[0].assign(ch[0].size(), LLONG_MAX / 4); dp[0][c0] = llabs(ch[0][c0].second);
        for (int i = 1; i < L; i++) {
            dp[i].assign(ch[i].size(), LLONG_MAX / 4); from[i].assign(ch[i].size(), -1);
            for (size_t j = 0; j < ch[i].size(); j++)
                for (size_t jp = 0; jp < ch[i - 1].size(); jp++) {
                    long long c = dp[i - 1][jp] + llabs(ch[i][j].first - ch[i - 1][jp].first) + llabs(ch[i][j].second);
                    if (c < dp[i][j]) { dp[i][j] = c; from[i][j] = jp; }
                }
        }
        for (size_t j = 0; j < ch[L - 1].size(); j++) {
            long long c = dp[L - 1][j] + llabs(eps + ch[0][c0].first - ch[L - 1][j].first);
            if (c < best) {
                best = c; bestc.assign(L, 0); bestc[L - 1] = j;
                for (int i = L - 1; i > 0; i--) bestc[i - 1] = from[i][bestc[i]];
                bestc[0] = c0;
            }
        }
    }
    if (best > 200) return "";
    W out;
    for (int i = 0; i < L; i++) {
        auto [hh, t] = ch[i][bestc[i]];
        out += pw('x', (int)t);
        long long nh = i + 1 < L ? ch[i + 1][bestc[i + 1]].first : ch[0][bestc[0]].first + eps;
        out += pw('y', (int)(nh - hh));
    }
    return cyc(out);
}
// Britton normal form in BS(n,n+1) with the exponent vector greedily shortened modulo the lattice L.
static W bs_normal_word(const W &o0, int n) {
    W o = o0;
    int xe = xexp(o);
    if (xe == 1) o = winv(o); else if (xe != -1) return "";
    vector<int> e; vector<long long> a;
    if (!britton(o, n, e, a)) return "";
    int k = e.size();
    if (k < 3) return "";
    auto cost = [&](const vector<long long> &v) { long long c = 0; for (auto t : v) c += llabs(t); return c; };
    for (bool imp = true; imp;) {
        imp = false;
        for (int i = 0; i < k && !imp; i++) {
            long long p = e[i] == -1 ? n + 1 : n, q = e[i] == -1 ? n : n + 1;
            for (int sgn = -1; sgn <= 1 && !imp; sgn += 2) {
                vector<long long> b = a;
                b[(i + k - 1) % k] -= sgn * p; b[i] += sgn * q;
                if (cost(b) < cost(a)) { a = b; imp = true; }
            }
        }
    }
    W out;
    for (int i = 0; i < k; i++) {
        if (llabs(a[i]) > 200) return "";
        out += e[i] == 1 ? "x" : "X"; out += pw('y', (int)a[i]);
    }
    return cyc(out);
}
// Macro moves: with one relator fixed in a standard form, replace the other by a normal form of its
// class in the quotient (Lemma 2.1).  Returns candidate pairs.
static vector<pair<W, W>> macro_moves(const W &a, const W &b) {
    vector<pair<W, W>> out;
    for (int i = 0; i < 2; i++) {
        const W &w = i ? b : a; const W &o = i ? a : b;
        vector<int> used;
        W m = wh_single(w, used);
        auto it = STD.find(canon(m));
        if (it == STD.end()) continue;
        char kind = it->second.first; int par = it->second.second;
        if (par < 2) continue;
        W target = kind == 'B' ? "X" + W(par, 'y') + "x" + W(par + 1, 'Y') : "XX" + W(par, 'y') + "x" + W(par, 'Y');
        W tc = canon(target);
        W oo = o;
        for (int t : used) oo = app(TR[t], oo);
        for (auto &sg : SG) {
            W v = app(sg, m);
            if (canon(v) != tc) continue;
            W o2 = app(sg, oo), nw;
            if (kind == 'B') nw = bs_normal_word(o2, par);
            else {
                deque<pair<int, i128>> f; int sc, eps;
                if (power_reduce(o2, par, f, sc, eps)) nw = power_normal_word(f, sc, par, eps);
            }
            if (!nw.empty()) out.push_back({cyc(v), nw});
            break;
        }
    }
    return out;
}

static string terminal(const W &a, const W &b, string &detail) {
    if (a.size() + b.size() <= 12) { detail = ""; return "short"; }
    for (int i = 0; i < 2; i++) {
        const W &w = i ? b : a; const W &o = i ? a : b;
        vector<int> used;
        W m = wh_single(w, used);
        if (m.size() == 1) return "primitive";
        auto it = STD.find(canon(m));
        bool cand = it != STD.end();
        if (!cand) continue;
        // find the signed permutation taking m to a cyclic form of the standard word
        char kind = it->second.first; int par = it->second.second;
        W target = kind == 'B' ? "X" + W(par, 'y') + "x" + W(par + 1, 'Y') : "XX" + W(par, 'y') + "x" + W(par, 'Y');
        W tc = canon(target);
        W oo = o;
        for (int t : used) oo = app(TR[t], oo);
        for (auto &sg : SG) {
            W v = app(sg, m);
            if (canon(v) != tc) continue;
            // v is a cyclic form of target or of its inverse; either way <<v>> = <<target>>
            W o2 = app(sg, oo);
            string res = kind == 'B' ? ms_win(o2, par) : (power_win(o2, par) ? "power" : "");
            if (!res.empty()) { detail = string(1, kind) + to_string(par) + " other=" + o2; return res; }
        }
    }
    return "";
}

int main(int argc, char **argv) {
    init_maps(); init_std();
    if (argc < 3) { fprintf(stderr, "usage\n"); return 2; }
    if (W(argv[1]) == "--test") {  // read "B n w" or "P d w" lines; print the terminal verdict
        ifstream in(argv[2]); char kind; int par; W w;
        if (argc > 3) { ifstream cf(argv[3]); string line, tag;
            while (getline(cf, line)) { if (line.empty() || line[0] == '#') continue; istringstream ss(line); ss >> tag;
                if (tag == "k3") { int n, a, b; ss >> n >> a >> b; K3.insert({n, a, b}); }
                if (tag == "k5") { int n, a, b, c, d; ss >> n >> a >> b >> c >> d; K5.insert({n, a, b, c, d}); } } }
        if (getenv("MACRO_TEST")) {  // print the macro normal word for "P d w" / "B n w"
            while (in >> kind >> par >> w) {
                W nw;
                if (kind == 'B') nw = bs_normal_word(w, par);
                else { deque<pair<int, i128>> f; int sc, eps; if (power_reduce(w, par, f, sc, eps)) nw = power_normal_word(f, sc, par, eps); }
                printf("%s\n", nw.empty() ? "-" : nw.c_str());
            }
            return 0;
        }
        while (in >> kind >> par >> w) {
            if (kind == 'B') { string r = ms_win(w, par); printf("%s\n", r.empty() ? "-" : r.c_str()); }
            else printf("%s\n", power_win(w, par) ? "power" : "-");
        }
        return 0;
    }
    W r0 = cyc(argv[1]), r1 = cyc(argv[2]);
    int maxlen = argc > 3 ? atoi(argv[3]) : 30;
    long long budget = argc > 4 ? atoll(argv[4]) : 1000000;
    int slack = argc > 5 ? atoi(argv[5]) : 6;
    if (argc > 6) {
        ifstream in(argv[6]); string tag;
        string line;
        while (getline(in, line)) {
            if (line.empty() || line[0] == '#') continue;
            istringstream ss(line); ss >> tag;
            if (tag == "k3") { int n, a, b; ss >> n >> a >> b; K3.insert({n, a, b}); }
            if (tag == "k5") { int n, a, b, c, d; ss >> n >> a >> b >> c >> d; K5.insert({n, a, b, c, d}); }
        }
    }
    double maxsec = argc > 7 ? atof(argv[7]) : 1e18;
    auto t0 = chrono::steady_clock::now();
    vector<pair<W, W>> st; vector<int> par; vector<int> lenv; vector<char> how;
    if (getenv("MACRO")) USE_MACRO = true;
    unordered_map<W, int> seen;
    auto s0 = wh_pair(r0, r1);
    st.push_back(s0); par.push_back(-1); how.push_back('S');
    if (getenv("BASIS_KEY")) USE_BASIS_KEY = true;
    seen[USE_BASIS_KEY ? basis_key(s0.first, s0.second) : key_of(s0.first, s0.second)] = 0;
    auto report = [&](int id, const string &why, const string &det) {
        vector<int> path; for (int i = id; i >= 0; i = par[i]) path.push_back(i);
        reverse(path.begin(), path.end());
        printf("TERMINAL %s %s\n", why.c_str(), det.c_str());
        for (int i : path) printf("  %c %s %s\n", how[i], st[i].first.c_str(), st[i].second.c_str());
        fflush(stdout);
    };
    {
        string det; string why = terminal(s0.first, s0.second, det);
        if (!why.empty()) { report(0, why, det); return 0; }
    }
    priority_queue<tuple<int, int, int>, vector<tuple<int, int, int>>, greater<>> pq;  // (len, depth/order, id)
    pq.push({(int)(s0.first.size() + s0.second.size()), 0, 0});
    long long pops = 0; int order = 0;
    while (!pq.empty() && pops < budget) {
        auto [L, ord, id] = pq.top(); pq.pop(); pops++;
        if ((pops & 1023) == 0) {
            double sec = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
            if ((pops & 16383) == 0) { fprintf(stderr, "pops %lld seen %zu len %d t %.0f\n", pops, seen.size(), L, sec); }
            if (sec > maxsec) break;
        }
        W a = st[id].first, b = st[id].second;
        int la = a.size(), lb = b.size();
        unordered_set<W> prods;
        for (int sgn = 0; sgn < 2; sgn++) {
            W bb = sgn ? winv(b) : b;
            for (int i = 0; i < la; i++) {
                W u = rot(a, i);
                for (int j = 0; j < lb; j++) {
                    W w = cyc(u + rot(bb, j));
                    if (w.empty()) continue;
                    if ((int)w.size() + min(la, lb) > maxlen + slack) continue;
                    prods.insert(canon(w));
                }
            }
        }
        vector<pair<W, W>> cands;
        for (const W &w : prods)
            for (int side = 0; side < 2; side++) {
                const W &kept = side ? a : b;
                if ((int)(w.size() + kept.size()) > maxlen + slack) continue;
                cands.push_back({w, kept});
            }
        size_t nprod = cands.size();
        if (USE_MACRO) for (auto &c : macro_moves(a, b)) cands.push_back(c);
        for (size_t ci = 0; ci < cands.size(); ci++) {
            {
                const W &w = cands[ci].first; const W &kept = cands[ci].second;
                auto q = wh_pair(w, kept);
                int Lq = q.first.size() + q.second.size();
                if (Lq > maxlen) continue;
                W k = USE_BASIS_KEY ? basis_key(q.first, q.second) : key_of(q.first, q.second);
                if (seen.count(k)) continue;
                int nid = st.size();
                seen[k] = nid; st.push_back(q); par.push_back(id); how.push_back(ci < nprod ? 'P' : 'M');
                string det; string why = terminal(q.first, q.second, det);
                if (!why.empty()) {
                    printf("pops %lld seen %zu\n", pops, seen.size());
                    report(nid, why, det); return 0;
                }
                pq.push({Lq, ++order, nid});
            }
        }
    }
    printf("NONE pops %lld seen %zu\n", pops, seen.size());
    return 1;
}
