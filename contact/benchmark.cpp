#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <random>
#include <stdexcept>
#include <vector>
using namespace std;
using U = uint64_t;
constexpr int N = 4096, Q = 32768;
constexpr double rad = 3.14159265358979323846 / 3, rt = 0.86602540378443864676;
int mod(int k, int n = 6) {
  int r = k % n;
  return r < 0 ? r + n : r;
}
struct P {
  double x, y;
};
struct A {
  int x, y, h;
};
P plusp(P a, P b) { return {a.x + b.x, a.y + b.y}; }
P neg(P p) { return {-p.x, -p.y}; }
P rot(P a, P b) { return {a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x}; }
P unit(int h) { return {cos(rad * h), sin(rad * h)}; }
A dir[] = {{1, 0, 0},  {0, 1, 0},  {-1, 1, 0},
           {-1, 0, 0}, {0, -1, 0}, {1, -1, 0}};
P tab[] = {{1, 0}, {.5, rt}, {-.5, rt}, {-1, 0}, {-.5, -rt}, {.5, -rt}};
A rotateax(int x, int y, int k, int h) {
  switch (mod(k)) {
  case 0:
    return {x, y, h};
  case 1:
    return {-y, x + y, h};
  case 2:
    return {-x - y, x, h};
  case 3:
    return {-x, -y, h};
  case 4:
    return {y, -x - y, h};
  default:
    return {x + y, -x, h};
  }
}
U pack(A z) {
  return U(z.x + 4096) | (U(z.y + 4096) << 14) | (U(z.h + 4096) << 28);
}
A decode(U w) {
  return {int(w & 16383) - 4096, int(w >> 14 & 16383) - 4096,
          int(w >> 28) - 4096};
}
A axial(P p, int h) {
  int y = int(round(p.y / rt));
  return {int(round(p.x - .5 * y)), y, h};
}
struct Out {
  int x, y, h, side, orientation, spin, phase;
};
Out readout(A a, int n) {
  return {a.x,
          a.y,
          mod(a.h),
          n % 3,
          mod(a.h - 2 * n),
          a.h - 2 * n,
          mod(5 * a.h + 6 * n, 30)};
}
bool equal(Out a, Out b) {
  return a.x == b.x && a.y == b.y && a.h == b.h && a.side == b.side &&
         a.orientation == b.orientation && a.spin == b.spin &&
         a.phase == b.phase;
}
int steps[N];
struct Ask {
  int i, j;
};
vector<Ask> qs;
using C = chrono::steady_clock;
double ns(C::time_point t) {
  return chrono::duration<double, nano>(C::now() - t).count();
}
volatile int sink;
template <int K> struct Model {
  using T = conditional_t<K == 3, pair<P, int>, conditional_t<K == 4, A, U>>;
  vector<T> p;
  Model() {
    if constexpr (K >= 3) {
      p.resize(N + 1);
      A a{};
      P q{};
      for (int i = 0; i <= N; i++) {
        if constexpr (K == 3)
          p[i] = {q, a.h};
        if constexpr (K == 4)
          p[i] = a;
        if constexpr (K >= 5)
          p[i] = pack(a);
        if (i == N)
          break;
        int k = mod(a.h);
        q = plusp(q, tab[k]);
        a.x += dir[k].x;
        a.y += dir[k].y;
        a.h += steps[i];
      }
    }
  }
  Out get(int l, int r) const {
    int n = r - l;
    if constexpr (K == 3) {
      auto [a, i] = p[l];
      auto [b, j] = p[r];
      return readout(axial(rot(plusp(b, neg(a)), tab[mod(-i)]), j - i), n);
    }
    if constexpr (K >= 4) {
      A a, b;
      if constexpr (K == 4) {
        a = p[l];
        b = p[r];
      } else {
        a = decode(p[l]);
        b = decode(p[r]);
      }
      if constexpr (K == 6) {
        int k = mod(-a.h), x = b.x - a.x, y = b.y - a.y;
        A u = dir[k], v = dir[(k + 1) % 6];
        return readout({u.x * x + v.x * y, u.y * x + v.y * y, b.h - a.h}, n);
      }
      return readout(rotateax(b.x - a.x, b.y - a.y, -a.h, b.h - a.h), n);
    }
    if constexpr (K == 2) {
      A a{};
      for (int i = l; i < r; i++) {
        auto d = dir[mod(a.h)];
        a.x += d.x;
        a.y += d.y;
        a.h += steps[i];
      }
      return readout(a, n);
    }
    P v[3] = {{0, 0}, {1, 0}, {.5, rt}};
    int h = 0;
    for (int i = l; i < r; i++) {
      int d = steps[i];
      h += d;
      P pivot = v[(i - l + 1) % 3], u = K == 0 ? unit(d - 2) : tab[mod(d - 2)];
      for (auto &x : v)
        x = plusp(pivot, rot(plusp(x, neg(pivot)), u));
    }
    return readout(axial(v[n % 3], h), n);
  }
};
template <int K> void bench(const vector<Out> &ref) {
  vector<double> build, times;
  size_t sz = 0;
  for (int rep = 0; rep < 6; rep++) {
    auto t = C::now();
    Model<K> m;
    build.push_back(ns(t) / 1000);
    sz = m.p.size() * sizeof(typename Model<K>::T);
    vector<Out> out(Q);
    t = C::now();
    for (int j = 0; j < Q; j++)
      out[j] = m.get(qs[j].i, qs[j].j);
    times.push_back(ns(t) / Q);
    for (int j = 0; j < Q; j++)
      if (!equal(out[j], ref[j]))
        throw runtime_error("query mismatch");
    sink = out.back().x;
  }
  sort(times.begin() + 1, times.end());
  sort(build.begin() + 1, build.end());
  cout << K << " " << sz << " " << build[3] << " " << times[3] << endl;
}
int main() {
  mt19937 rng(553);
  for (auto &d : steps)
    d = int(rng() % 3) - 1;
  vector<Out> ref;
  Model<2> m;
  for (int j = 0; j < Q; j++) {
    int i = rng() % (N - 128), r = i + 1 + rng() % 128;
    qs.push_back({i, r});
    ref.push_back(m.get(i, r));
  }
  cout << "method prefix_bytes setup_us query_ns" << endl;
  bench<0>(ref);
  bench<1>(ref);
  bench<2>(ref);
  bench<3>(ref);
  bench<4>(ref);
  bench<5>(ref);
  bench<6>(ref);
}
