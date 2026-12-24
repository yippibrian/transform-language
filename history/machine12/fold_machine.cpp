#include <iostream>
#include <unordered_map>
#include <vector>

// ============================================================
// FOLD–SPIN MACHINE WITH EXPLICIT OPERATOR STRUCTURE
// ------------------------------------------------------------
// Conceptual tetrad:
//   - Forms       : states, representations (FoldState, MultiWheelState)
//   - Operators   : transformations (generative / projective / corrective / compositional)
//   - Constraints : moduli, coprime charts, nesting rules
//   - Contexts    : configurations that select and compose operators
//
// Machine Description:
//   - Generative operators do pure fold updates.
//   - Projective operators live on MultiWheelMachine (π maps).
//   - Corrective operators enforce charts and measure drift/curvature.
//   - Compositional operators (contexts) assemble these into a state machine.
// ============================================================

// ============================================================
// FORMS: BASIC STATE REPRESENTATIONS
// ============================================================

struct FoldState {
    std::int64_t spin;     // s
    std::int64_t residue;  // r, 0 <= r < W in canonical normalization
};

struct WheelLevel;

// Multi-wheel state: one FoldState per wheel.
struct MultiWheelState {
    std::vector<FoldState> levels;
};


// ============================================================
// CONSTRAINTS: GCD, COPRIME CHARTS
// ============================================================

// Helper: compute gcd(a,b) for int64.
static std::int64_t gcd64(std::int64_t a, std::int64_t b) noexcept {
    // IMPORTANT: avoid UB on INT64_MIN when taking abs().
    // Convert signed values to an unsigned magnitude using two's-complement wrap semantics.
    auto uabs = [](std::int64_t x) -> std::uint64_t {
        const std::uint64_t ux = static_cast<std::uint64_t>(x);
        return (x < 0) ? (static_cast<std::uint64_t>(0) - ux) : ux;
    };

    std::uint64_t ua = uabs(a);
    std::uint64_t ub = uabs(b);

    while (ub != 0) {
        std::uint64_t t = ua % ub;
        ua = ub;
        ub = t;
    }
    // gcd always fits in int64 for int64 inputs.
    return static_cast<std::int64_t>(ua);
}

// Snap residue r mod W into the nearest coprime representative
// in U_W = { r ∈ [0,W) : gcd(r,W)=1 }.
static std::int64_t snap_to_coprime(std::int64_t r, std::int64_t W) {
    if (W <= 0) {
        throw std::invalid_argument("snap_to_coprime requires positive modulus W");
    }
    if (W == 1) {
        // The only residue class modulo 1 is 0, which we treat as trivially coprime in this degenerate chart.
        return 0;
    }

    // Normalize r into [0, W).
    r %= W;
    if (r < 0) r += W;

    if (gcd64(r, W) == 1) {
        return r;
    }

    // Search outward from r: r+offset, r-offset, wrapping mod W.
    for (std::int64_t offset = 1; offset < W; ++offset) {
        std::int64_t up   = r + offset;
        std::int64_t down = r - offset;

        up %= W;
        if (up < 0) up += W;

        down %= W;
        if (down < 0) down += W;

        if (gcd64(up, W) == 1)   return up;
        if (gcd64(down, W) == 1) return down;
    }

    // Should not occur for W>1, but return normalized r as fallback.
    return r;
}

struct IContextAssets {
    virtual ~IContextAssets() = default;
};

// ---------- Coprime chart assets: O(1) snapping via precomputed map

struct CoprimeChartAssets final : IContextAssets {
    std::int64_t W = 0;
    std::vector<std::uint8_t> is_coprime;       // size W: 1 if gcd(r,W)=1
    std::vector<std::int64_t> nearest_coprime;  // size W: snapped representative

    explicit CoprimeChartAssets(std::int64_t modulus)
        : W(modulus)
    {
        if (W <= 0) throw std::invalid_argument("CoprimeChartAssets requires positive W");
        if (W == 1) {
            is_coprime = {1};
            nearest_coprime = {0};
            return;
        }

        is_coprime.assign(static_cast<std::size_t>(W), 0);
        nearest_coprime.assign(static_cast<std::size_t>(W), 0);

        for (std::int64_t r = 0; r < W; ++r) {
            is_coprime[static_cast<std::size_t>(r)] = (gcd64(r, W) == 1) ? 1 : 0;
        }

        // Precompute nearest_coprime[r] using the SAME search policy as snap_to_coprime():
        // outward search: r+offset then r-offset
        for (std::int64_t r = 0; r < W; ++r) {
            if (is_coprime[static_cast<std::size_t>(r)]) {
                nearest_coprime[static_cast<std::size_t>(r)] = r;
                continue;
            }
            // Search outward
            for (std::int64_t offset = 1; offset < W; ++offset) {
                std::int64_t up = (r + offset) % W;
                std::int64_t down = (r - offset) % W;
                if (down < 0) down += W;

                if (is_coprime[static_cast<std::size_t>(up)]) {
                    nearest_coprime[static_cast<std::size_t>(r)] = up;
                    break;
                }
                if (is_coprime[static_cast<std::size_t>(down)]) {
                    nearest_coprime[static_cast<std::size_t>(r)] = down;
                    break;
                }
            }
        }
    }

    std::int64_t snap(std::int64_t r) const noexcept {
        if (W <= 0) return 0;
        r %= W;
        if (r < 0) r += W;
        return nearest_coprime[static_cast<std::size_t>(r)];
    }
};

// ---------- Trig table assets: cos/sin lookup per residue

struct TrigTableAssets final : IContextAssets {
    std::int64_t W = 0;
    std::vector<double> cos_table; // size W
    std::vector<double> sin_table; // size W

    explicit TrigTableAssets(std::int64_t modulus)
        : W(modulus)
    {
        if (W <= 0) throw std::invalid_argument("TrigTableAssets requires positive W");
        cos_table.resize(static_cast<std::size_t>(W));
        sin_table.resize(static_cast<std::size_t>(W));

        const double two_pi = 2.0 * std::acos(-1.0);
        for (std::int64_t r = 0; r < W; ++r) {
            double angle = two_pi * static_cast<double>(r) / static_cast<double>(W);
            cos_table[static_cast<std::size_t>(r)] = std::cos(angle);
            sin_table[static_cast<std::size_t>(r)] = std::sin(angle);
        }
    }

    std::pair<double,double> phasor(std::int64_t r) const noexcept {
        if (W <= 0) return {1.0, 0.0};
        r %= W;
        if (r < 0) r += W;
        std::size_t idx = static_cast<std::size_t>(r);
        return {cos_table[idx], sin_table[idx]};
    }
};


static inline std::int64_t snap_to_coprime_cached(std::int64_t r,
                                                  const CoprimeChartAssets& chart) noexcept {
    return chart.snap(r);
}

// floor_div for positive divisor W (>0):
//   q = floor(r_sum / W) even when r_sum < 0
static inline __int128 floor_div_pos(__int128 a, __int128 d) noexcept {
    // Preconditions: d > 0
    __int128 q = a / d;  // truncates toward zero in C++
    __int128 r = a % d;
    if (r != 0 && a < 0) {
        // Adjust to floor when negative and non-exact
        q -= 1;
    }
    return q;
}

// ============================================================
// CLAIM 1: CORE FOLD–SPIN OPERATOR (OPTION 1)
// ------------------------------------------------------------
// This section defines the irreducible core of the invention:
//   - Representation of a number n as (spin, residue) with n = spin*W + residue
//   - Dividerless update operator T_{W,Δ}
//   - Exact reconstruction n = spin*W + residue
//   - Single wheel modulus W
// ============================================================
// CORE GENERATIVE OPERATOR ON A SINGLE WHEEL
// ------------------------------------------------------------
// This is the irreducible fold–spin primitive T_{W,Δ}.
// ============================================================

class FoldMachineCore {
public:
    explicit FoldMachineCore(std::int64_t wheel_modulus)
        : W_(wheel_modulus)
    {
        if (W_ <= 0) {
            throw std::invalid_argument("Wheel modulus W must be positive");
        }
    }

    std::int64_t modulus() const noexcept {
        return W_;
    }

    // Generative operator T_{W,Δ} : (s,r) ↦ (s',r')
    // with n' = s'*W + r' = n + Δ exactly.
    FoldState fold(const FoldState& state, std::int64_t delta) const {
        // Widen all intermediates to avoid signed overflow UB and preserve exactness.
        // We compute:
        //   r_sum = r + Δ
        //   q = floor(r_sum / W)
        //   r' = r_sum - qW, canonicalized to [0, W)
        //   s' = s + q

        const __int128 W = static_cast<__int128>(W_);
        const __int128 r_sum = static_cast<__int128>(state.residue) + static_cast<__int128>(delta);

        __int128 q128 = floor_div_pos(r_sum, W);
        __int128 r128 = r_sum - q128 * W; // should already be in [0, W) after floor division

        // Defensive canonicalization (kept for robustness and to mirror old behavior).
        if (r128 < 0) {
            r128 += W;
            q128 -= 1;
        } else if (r128 >= W) {
            r128 -= W;
            q128 += 1;
        }

        // Range-check q and next spin before narrowing back to int64.
        if (q128 < static_cast<__int128>((std::numeric_limits<std::int64_t>::min)()) ||
            q128 > static_cast<__int128>((std::numeric_limits<std::int64_t>::max)())) {
            throw std::overflow_error("FoldMachineCore::fold quotient (q) overflow");
        }

        const __int128 next_spin =
            static_cast<__int128>(state.spin) + q128;

        if (next_spin < static_cast<__int128>((std::numeric_limits<std::int64_t>::min)()) ||
            next_spin > static_cast<__int128>((std::numeric_limits<std::int64_t>::max)())) {
            throw std::overflow_error("FoldMachineCore::fold next spin overflow");
        }

        // r' must fit in int64 and be canonical [0, W_)
        if (r128 < 0 || r128 >= W) {
            throw std::logic_error("FoldMachineCore::fold produced non-canonical residue");
        }
        if (r128 > static_cast<__int128>((std::numeric_limits<std::int64_t>::max)())) {
            throw std::overflow_error("FoldMachineCore::fold residue overflow");
        }

        FoldState next{
            static_cast<std::int64_t>(next_spin),
            static_cast<std::int64_t>(r128)
        };
        return next;
    }

    // Reconstruct the exact integer value from the fold–spin state
    std::int64_t reconstruct(const FoldState& state) const {
        // Robust reconstruction: compute in __int128, then range-check once.
        const __int128 n = static_cast<__int128>(state.spin) * static_cast<__int128>(W_)
                         + static_cast<__int128>(state.residue);
        if (n < static_cast<__int128>((std::numeric_limits<std::int64_t>::min)()) ||
            n > static_cast<__int128>((std::numeric_limits<std::int64_t>::max)())) {
            throw std::overflow_error("FoldMachineCore::reconstruct overflow");
        }
        return static_cast<std::int64_t>(n);
    }

private:
    std::int64_t W_;
};

// ============================================================
// CLAIM 2+: EXTENDED FOLD MACHINE ARCHITECTURE (OPTION 2)
// ------------------------------------------------------------
// This section extends the core fold–spin operator into a multi-wheel
// architecture and adds dependent features (projection, drift, curvature, etc.).
// The extended features all *depend* on the core FoldMachineCore, making it
// clear that the core is the primitive claim and the multi-wheel system is
// structurally built on top of it.
//
// MULTI-WHEEL GEOMETRY: LEVELS, PROJECTIONS, DRIFT, CURVATURE
// ------------------------------------------------------------
// This is the geometric / projective layer. It knows about:
//   - wheel tower (moduli, nesting)
//   - projections π (integer/residue)
//   - drift and curvature between levels
// Operators here are mostly "projective" and "corrective".
// ============================================================

struct WheelLevel {
    std::int64_t   modulus;  // W_i
    FoldMachineCore core;    // generative operator at this wheel

    explicit WheelLevel(std::int64_t W)
        : modulus(W), core(W) {}
};

class MultiWheelMachine {
public:
    explicit MultiWheelMachine(const std::vector<std::int64_t>& moduli,
                               bool require_nested = true) {
        if (moduli.empty()) {
            throw std::invalid_argument("At least one wheel modulus is required");
        }
        for (std::size_t i = 0; i < moduli.size(); ++i) {
            if (moduli[i] <= 0) {
                throw std::invalid_argument("Wheel modulus must be positive");
            }
            if (require_nested && i > 0) {
                if (moduli[i] % moduli[i - 1] != 0) {
                    throw std::invalid_argument(
                        "Moduli must form a divisibility chain W_i | W_{i+1} "
                        "when require_nested=true");
                }
            }
            levels_.emplace_back(moduli[i]);
        }
    }

    std::size_t levels() const noexcept {
        return levels_.size();
    }

    const WheelLevel& level(std::size_t i) const {
        if (i >= levels_.size()) {
            throw std::out_of_range("Wheel level index out of range");
        }
        return levels_[i];
    }

    std::int64_t effective_modulus(std::size_t i) const {
        return level(i).modulus;
    }

    // -------- Single-wheel generative & reconstruction (delegates to cores)

    FoldState fold_at_level(std::size_t i,
                            const FoldState& state,
                            std::int64_t delta) const {
        return level(i).core.fold(state, delta);
    }

    std::int64_t reconstruct_at_level(std::size_t i,
                                      const FoldState& state) const {
        return level(i).core.reconstruct(state);
    }

    // -------- FORMS: make zero state

    MultiWheelState make_zero_state() const {
        MultiWheelState s;
        s.levels.resize(levels_.size());
        for (std::size_t i = 0; i < levels_.size(); ++i) {
            s.levels[i] = FoldState{0, 0};
        }
        return s;
    }

    // -------- PROJECTIVE OPERATORS (π maps)

    // π: integer → residue at level i
    std::int64_t project_integer(std::size_t i, std::int64_t n) const {
        if (i >= levels_.size()) {
            throw std::out_of_range("Wheel level index out of range");
        }
        std::int64_t W = level(i).modulus;
        if (W <= 0) {
            throw std::logic_error("Invalid wheel modulus");
        }
        std::int64_t r = n % W;
        if (r < 0) r += W;
        return r;
    }

    // Helper: mod reduction in __int128 that returns a canonical [0, mod) int64.
    static std::int64_t mod_pos_128(__int128 x, std::int64_t mod) {
        if (mod <= 0) throw std::invalid_argument("mod_pos_128 requires positive modulus");
        __int128 m = static_cast<__int128>(mod);
        __int128 r = x % m;
        if (r < 0) r += m;
        return static_cast<std::int64_t>(r);
    }

    // π_{fine→coarse}: FoldState at fine level → residue at coarse level
    std::int64_t project_residue(std::size_t fine_level,
                                 std::size_t coarse_level,
                                 const FoldState& fine_state) const {
        if (fine_level >= levels_.size() || coarse_level >= levels_.size()) {
            throw std::out_of_range("Wheel level index out of range");
        }
        // IMPORTANT: do NOT reconstruct to int64 here. Use __int128 so drift/curvature
        // measurements remain defined for long streams, even when int64 reconstruction
        // would overflow/throw.
        const std::int64_t Wf = level(fine_level).modulus;
        const std::int64_t Wc = level(coarse_level).modulus;
        if (Wf <= 0 || Wc <= 0) {
            throw std::logic_error("Invalid wheel modulus");
        }

        // Fast-path for nested wheels: if Wc | Wf then (s*Wf + r) mod Wc == r mod Wc.
        // This avoids wide reconstruction and a (potentially expensive) modulo on a large integer.
        if (Wf % Wc == 0) {
            std::int64_t r = fine_state.residue % Wc;
            if (r < 0) r += Wc;
            return r;
        }

        const __int128 n_fine = static_cast<__int128>(fine_state.spin) * static_cast<__int128>(Wf)
                              + static_cast<__int128>(fine_state.residue);
        return mod_pos_128(n_fine, Wc);
    }

    // -------- CORRECTIVE / MEASUREMENT OPERATORS (drift, curvature)

    // ============================================================================
    // DEPENDENT CLAIM: DRIFT BETWEEN WHEEL LEVELS UNDER RESTRICTED CHART U_W
    // ----------------------------------------------------------------------------
    // DRIFT is defined as the discrepancy between:
    //
    //   (1) the *ideal projection* of the fine-level state into the coarse wheel,
    //       i.e.      r_fine_projected = (n_fine mod W_coarse),
    //
    // and
    //
    //   (2) the *actual coarse-level residue* after its own fold update.
    //
    // However, in many embodiments drift is not evaluated in the full residue
    // space, but in the *effective chart* U_W (e.g. coprime residues). This is
    // performed by applying the snapping operator π_U:
    //
    //       r_eff  = π_U(r)
    //
    // Drift in the effective chart is then:
    //
    //       D = π_U(r_fine_projected) – π_U(r_coarse_actual),
    //
    // normalized into a symmetric range, e.g., (-W/2, W/2].
    // ============================================================================

    std::int64_t drift(std::size_t coarse_level,
                       std::size_t fine_level,
                       const FoldState& coarse_state,
                       const FoldState& fine_state,
                       const CoprimeChartAssets* chart = nullptr) const {

        if (coarse_level >= levels_.size() || fine_level >= levels_.size()) {
            throw std::out_of_range("Wheel level index out of range");
        }
        if (coarse_level >= fine_level) {
            throw std::invalid_argument("coarse_level must be < fine_level for drift");
        }

        // Ideal projection of fine into coarse.
        std::int64_t Wc     = level(coarse_level).modulus;
        std::int64_t projected = project_residue(fine_level, coarse_level, fine_state);

        // Actual coarse residue.
        std::int64_t r_coarse  = coarse_state.residue;

        // Snap both to coprime chart U_Wc.
        // If a cached chart is provided, use it; otherwise fall back to ad hoc snapping.
        std::int64_t projected_eff = chart ? snap_to_coprime_cached(projected, *chart)
                                           : snap_to_coprime(projected, Wc);
        std::int64_t r_coarse_eff  = chart ? snap_to_coprime_cached(r_coarse, *chart)
                                           : snap_to_coprime(r_coarse,  Wc);

        std::int64_t d = projected_eff - r_coarse_eff;

        // Normalize into (-Wc/2, Wc/2].
        if (d > Wc / 2) {
            d -= Wc;
        } else if (d <= -Wc / 2) {
            d += Wc;
        }
        return d;
    }

    // ============================================================================
    // DEPENDENT CLAIM: CURVATURE OF AN UPDATE BETWEEN WHEEL LEVELS
    // ----------------------------------------------------------------------------
    // CURVATURE measures the *path-dependence* of folding an update Δ across
    // multiple wheel levels when interpreted through the restricted chart U_W.
    //
    // We compare two paths:
    //
    //   PATH A: project first, then update
    //
    //      r0  = π_U( n_fine mod W_coarse )
    //      rA  = π_U( fold_Wcoarse(r0, Δ) )
    //
    //   PATH B: update first, then project
    //
    //      r1  = fold_Wfine(fine_state, Δ)
    //      rB  = π_U( n1_fine mod W_coarse ),
    //
    // Curvature is then defined (in the effective chart) as
    //
    //      C = rB – rA    (normalized symmetrically)
    //
    // In ideal arithmetic with unrestricted residues, these two paths commute
    // and C = 0. In the Fold Machine, when the coarse chart is restricted to
    // U_W the snapping operator π_U makes the two paths non-commutative.
    // Curvature therefore reveals *projection failure* and *chart deviation*
    // between wheel levels, even for simple update streams.
    // ============================================================================

    // Curvature with optional cached coprime chart assets.
    std::int64_t curvature(std::size_t coarse_level,
                           std::size_t fine_level,
                           const FoldState& fine_state,
                           std::int64_t delta,
                           const CoprimeChartAssets* chart = nullptr) const {
        if (coarse_level >= levels_.size() || fine_level >= levels_.size()) {
            throw std::out_of_range("Wheel level index out of range");
        }
        if (coarse_level >= fine_level) {
            throw std::invalid_argument("coarse_level must be < fine_level for curvature");
        }

        std::int64_t Wc = level(coarse_level).modulus;

        // PATH A: project fine to coarse, snap, then step at coarse.
        std::int64_t r_before_proj = project_residue(fine_level, coarse_level, fine_state);
        std::int64_t r_before_eff  = chart ? snap_to_coprime_cached(r_before_proj, *chart)
                                           : snap_to_coprime(r_before_proj, Wc);
        FoldState coarse_state_eff{0, r_before_eff};
        FoldState coarse_next = fold_at_level(coarse_level, coarse_state_eff, delta);
        std::int64_t r_A_eff = chart ? snap_to_coprime_cached(coarse_next.residue, *chart)
                                     : snap_to_coprime(coarse_next.residue, Wc);

        // PATH B: step at fine, then project to coarse, snap.
        FoldState fine_next = fold_at_level(fine_level, fine_state, delta);
        std::int64_t r_after_proj = project_residue(fine_level, coarse_level, fine_next);
        std::int64_t r_B_eff      = chart ? snap_to_coprime_cached(r_after_proj, *chart)
                                          : snap_to_coprime(r_after_proj, Wc);

        std::int64_t curvature_val = r_B_eff - r_A_eff;

        // Normalize into (-Wc/2, Wc/2].
        if (curvature_val > Wc / 2) {
            curvature_val -= Wc;
        } else if (curvature_val <= -Wc / 2) {
            curvature_val += Wc;
        }
        return curvature_val;
    }

    // --------------------------------------------------------
    // CLAIM 7: SIEVE-LIKE COMPOSITE SHADOW MAP
    // --------------------------------------------------------
    // As a simple demonstration, we provide a method that marks
    // residues that are "shadowed" (composite) by small primes
    // up to some limit. This is conceptually akin to a sieve
    // on the wheel modulo W.
    //
    // Added (demo enhancements):
    //   - Representation switching: integer ↔ (spin,residue)
    //     at different bases.
    //   - Chart vs substrate: curvature is 0 in the full residue
    //     space, but appears when we enforce a restricted chart
    //     (coprime snapping) = representation-level "correction
    //     choreography".
    //   - Magic-square construction as a state-machine: a
    //     generator move plus a correction move (Siamese method)
    //     that "absorbs zig-zag" procedurally.
    // --------------------------------------------------------

    // If `primes` is non-empty, this marks residues divisible by any listed prime.
    // If `primes` is empty, this defaults to the wheel's composite shadow:
    //   shadow[r] = (gcd(r, W) != 1)
    // and may use a cached coprime chart when provided.
    std::vector<bool> sieve_shadow_map(std::size_t level_index,
                                       const std::vector<std::int64_t>& primes,
                                       const CoprimeChartAssets* chart = nullptr) const {
        if (level_index >= levels_.size()) {
            throw std::out_of_range("Wheel level index out of range");
        }
        std::int64_t W = level(level_index).modulus;
        if (W <= 0) {
            throw std::logic_error("Invalid wheel modulus");
        }

        std::vector<bool> shadow(static_cast<std::size_t>(W), false);

        // Prime-driven sieve shadow.
        if (!primes.empty()) {
            for (std::int64_t p_in : primes) {
                if (p_in == 0) continue;

                // Robust magnitude (avoid UB on INT64_MIN).
                const std::uint64_t pu = (p_in < 0)
                    ? (static_cast<std::uint64_t>(0) - static_cast<std::uint64_t>(p_in))
                    : static_cast<std::uint64_t>(p_in);

                if (pu <= 1) continue;

                // If p > W, only residue 0 is divisible by p in [0, W).
                if (pu > static_cast<std::uint64_t>(W)) {
                    shadow[0] = true;
                    continue;
                }

                const std::int64_t p = static_cast<std::int64_t>(pu);

                // Mark residues divisible by p.
                for (std::int64_t r = 0; r < W; r += p) {
                    shadow[static_cast<std::size_t>(r)] = true;
                }
            }
            return shadow;
        }

        // Default: composite shadow of the wheel (use cached chart if it matches).
        if (chart && chart->W == W && chart->is_coprime.size() == static_cast<std::size_t>(W)) {
            for (std::int64_t r = 0; r < W; ++r) {
                shadow[static_cast<std::size_t>(r)] =
                    (chart->is_coprime[static_cast<std::size_t>(r)] == 0);
            }
            return shadow;
        }

        // Fallback: compute via gcd.
        for (std::int64_t r = 0; r < W; ++r) {
            shadow[static_cast<std::size_t>(r)] = (gcd64(r, W) != 1);
        }
        return shadow;
    }

    // --------------------------------------------------------
    // CLAIM 8: FFT-LIKE BLOCK TRANSFORM ON A WHEEL
    // --------------------------------------------------------
    // A toy "FFT-like" transform that maps a vector of residues
    // into a vector of complex-like pairs (cos, sin) using
    // wheel-based angles. This is a placeholder for more
    // sophisticated block transformations that are naturally
    // associated with periodic residue structures.
    // --------------------------------------------------------

    struct ComplexLike {
        double re;
        double im;
    };

    // FFT-like transform with optional cached trig table.
    std::vector<ComplexLike> fft_like_transform(std::size_t level_index,
                                                const std::vector<std::int64_t>& residues,
                                                const TrigTableAssets* trig = nullptr) const {
        if (level_index >= levels_.size()) {
            throw std::out_of_range("Wheel level index out of range");
        }
        std::int64_t W = level(level_index).modulus;
        if (W <= 0) {
            throw std::logic_error("Invalid wheel modulus");
        }

        std::vector<ComplexLike> out;
        out.reserve(residues.size());

        for (std::int64_t r : residues) {

            r %= W;
            if (r < 0) r += W;

            ComplexLike z{};
            if (trig) {
                auto [c, s] = trig->phasor(r);
                z = ComplexLike{c, s};
            } else {
                const double two_pi = 2.0 * std::acos(-1.0);
                double angle = two_pi * static_cast<double>(r) / static_cast<double>(W);
                z = ComplexLike{std::cos(angle), std::sin(angle)};
            }
            out.push_back(z);
        }
        return out;
    }

    // Expose underlying levels if needed.
    const std::vector<WheelLevel>& wheel_levels() const noexcept { return levels_; }

private:
    std::vector<WheelLevel> levels_;
};

// Policy: how to interpret/apply curvature corrections.
enum class CorrectionMode : std::uint8_t {
    MeasureOnly   = 0,  // compute drift/curvature, do not mutate stored state
    PhysicalApply = 1   // compute drift/curvature, and apply curvature via fold()
};

// ============================================================
// OPERATOR FAMILIES: GENERATIVE / CORRECTIVE / COMPOSITIONAL
// ------------------------------------------------------------
// Here we make the operator structure explicit.
//   - MultiWheelGenerativeOp  : pure generative step across all wheels.
//   - MultiWheelCorrectiveOp  : drift/curvature measurement + optional correction.
//   - MultiWheelContextOp     : COMPOSITIONAL operator (context) that chains them.
// ============================================================

// Pure generative operator: apply fold at each level independently.
struct MultiWheelGenerativeOp {
    const MultiWheelMachine* machine;  // context for geometry

    // Allocation-free streaming form: write the result into an existing buffer.
    // Reuse `out` across many steps to avoid per-step allocations.
    void apply_into(MultiWheelState& out,
                    const MultiWheelState& state,
                    std::int64_t delta) const {
        if (!machine) {
            throw std::logic_error("MultiWheelGenerativeOp: null machine");
        }
        const std::size_t n = machine->levels();
        if (state.levels.size() != n) {
            throw std::invalid_argument("MultiWheelState has wrong number of levels");
        }

        // Resize only if needed. If `out.levels` is already correctly sized,
        // this does not allocate.
        if (out.levels.size() != n) {
            out.levels.resize(n);
        }

        for (std::size_t i = 0; i < n; ++i) {
            out.levels[i] = machine->fold_at_level(i, state.levels[i], delta);
        }
    }

    MultiWheelState operator()(const MultiWheelState& state,
                               std::int64_t delta) const {
        MultiWheelState next;
        apply_into(next, state, delta);
        return next;
    }
};

// Corrective operator: measure drift/curvature and optionally apply curvature
// as a small correction on coarse levels. This operator is *purely geometric*
// and does not itself decide when to run; that is the job of composition/context.
struct MultiWheelCorrectiveOp {
    const MultiWheelMachine* machine;

    MultiWheelState operator()(const MultiWheelState& generated,
                               // previous = pre-step boundary (the state we stepped from)
                               // generated = post-step boundary BEFORE any correction
                               const MultiWheelState& previous,
                               std::int64_t delta,
                               // Optional per-coarse-level chart assets.
                               // If provided, charts[coarse] is used for drift/curvature at that coarse wheel.
                               // (nullptr entries fall back to ad hoc snapping.)
                               const std::vector<const CoprimeChartAssets*>* charts = nullptr,
                               std::vector<std::int64_t>* out_drift = nullptr,
                               std::vector<std::int64_t>* out_curvature = nullptr,
                               CorrectionMode mode = CorrectionMode::MeasureOnly) const {
        if (!machine) {
            throw std::logic_error("MultiWheelCorrectiveOp: null machine");
        }
        if (generated.levels.size() != machine->levels() ||
            previous.levels.size()  != machine->levels()) {
            throw std::invalid_argument("MultiWheelState has wrong number of levels");
        }

        MultiWheelState corrected = generated;

        std::size_t num_levels = machine->levels();
        std::size_t num_pairs  = (num_levels > 1) ? (num_levels - 1) : 0;
        if (out_drift) {
            out_drift->assign(num_pairs, 0);
        }
        if (out_curvature) {
            out_curvature->assign(num_pairs, 0);
        }

        for (std::size_t coarse = 0; coarse + 1 < num_levels; ++coarse) {
            std::size_t fine = coarse + 1;

            const CoprimeChartAssets* chart = nullptr;
            if (charts && coarse < charts->size()) {
                chart = (*charts)[coarse];
            }

            // Boundary convention (pick ONE and stick to it):
            //  - drift is a POST-STEP diagnostic (computed on generated state)
            //  - curvature is a PRE-STEP signal for this delta (computed from previous + delta)
            //
            // This avoids mixing “times” by measuring drift on a partially-corrected state.
            const std::int64_t d = machine->drift(coarse, fine,
                                                  generated.levels[coarse],
                                                  generated.levels[fine],
                                                  chart);
            const std::int64_t c = machine->curvature(coarse, fine,
                                                      previous.levels[fine],
                                                      delta,
                                                      chart);

            if (out_drift) {
                (*out_drift)[coarse] = d;
            }
            if (out_curvature) {
                (*out_curvature)[coarse] = c;
            }

            // Apply curvature as a small corrective update to coarse level,
            // *only* if the context chooses to treat curvature as a physical control input.
            if (mode == CorrectionMode::PhysicalApply && c != 0) {
                corrected.levels[coarse] =
                    machine->fold_at_level(coarse, corrected.levels[coarse], c);
            }
        }

        return corrected;
    }
};

// ============================================================
// CONTEXT ASSETS: IMMUTABLE, MEMOIZED MAPS/TABLES PER CONTEXT
// ------------------------------------------------------------
// Goal:
//   - Avoid ad hoc rebuilding in main() or inside operators.
//   - Build assets lazily the first time a context is used.
//   - Reuse thereafter.
//   - Adding a new context = add a new Assets type + one getter.
// ============================================================

// ---------- Context Key (what "context" means for caching)

enum class ContextKind : std::uint8_t {
    CoprimeChart = 1,
    TrigTable    = 2,
    // Future examples:
    // FFTPlan   = 3,
    // SieveMask = 4,
};

struct ContextKey {
    ContextKind kind;
    std::int64_t W;     // primary wheel modulus
    std::int64_t aux;   // optional (e.g., FFT block size); 0 if unused

    bool operator==(const ContextKey& other) const noexcept {
        return kind == other.kind && W == other.W && aux == other.aux;
    }
};

struct ContextKeyHash {
    std::size_t operator()(const ContextKey& k) const noexcept {
        // Simple mixed hash; good enough for small caches.
        std::size_t h1 = std::hash<std::uint8_t>{}(static_cast<std::uint8_t>(k.kind));
        std::size_t h2 = std::hash<std::int64_t>{}(k.W);
        std::size_t h3 = std::hash<std::int64_t>{}(k.aux);
        // Combine
        return h1 ^ (h2 + 0x9e3779b97f4a7c15ULL + (h1<<6) + (h1>>2))
                  ^ (h3 + 0x9e3779b97f4a7c15ULL + (h2<<6) + (h2>>2));
    }
};

// ---------- Base class for assets (optional but handy)


// ---------- Context cache: lazy build + reuse

class ContextCache {
public:
    template <typename T, typename BuilderFn>
    std::shared_ptr<const T> get_or_build(const ContextKey& key, BuilderFn&& builder) {
        std::lock_guard<std::mutex> lock(mu_);
        auto it = cache_.find(key);
        if (it != cache_.end()) {
            // Safe downcast: we control insertions by key->type via getters.
            return std::static_pointer_cast<const T>(it->second);
        }
        // Builder returns a shared_ptr<const T>, no raw new.
        std::shared_ptr<const T> built = builder();
        cache_.emplace(key, built);
        return built;
    }

private:
    std::mutex mu_;
    std::unordered_map<ContextKey, std::shared_ptr<const IContextAssets>, ContextKeyHash> cache_;
};

// ---------- Helpers: make it painless to use assets in existing code

// ============================================================
// CONTEXT OPERATOR (COMPOSITION) + ASSET ACCESS
// ------------------------------------------------------------
// This is the "machine context" in the runtime sense:
//   - Holds operator composition policy (gen + corr)
//   - Provides access to memoized immutable assets
// ============================================================

class MultiWheelContext {
public:
    explicit MultiWheelContext(const MultiWheelMachine* machine,
                               std::shared_ptr<ContextCache> cache = std::make_shared<ContextCache>())
        : machine_(machine), cache_(std::move(cache))
    {
        if (!machine_) throw std::invalid_argument("MultiWheelContext requires non-null machine");
        gen_.machine = machine_;
        corr_.machine = machine_;
    }

    // If false, ctx.step() measures drift/curvature in the "full residue" substrate (chart=nullptr).
    // Thread-safe: this flag may be toggled while other threads call ctx.step().
    void set_use_coprime_charts_for_measurement(bool enabled) noexcept {
        use_coprime_charts_.store(enabled, std::memory_order_relaxed);
    }

    bool use_coprime_charts_for_measurement() const noexcept {
        return use_coprime_charts_.load(std::memory_order_relaxed);
    }

    // ---- Operators: the same composition you already have
    MultiWheelState step(const MultiWheelState& state,
                         std::int64_t delta,
                         std::vector<std::int64_t>* out_drift = nullptr,
                         std::vector<std::int64_t>* out_curvature = nullptr) const {
        MultiWheelState generated = gen_(state, delta);

        // Bind memoized assets into the corrective pipeline so that drift/curvature
        // inside ctx.step() are computed with the same chart semantics as any
        // external “signal” measurements (and do so without per-step allocations).
        const std::vector<const CoprimeChartAssets*>* charts =
            (use_coprime_charts_for_measurement()) ? coprime_charts_for_pairs() : nullptr;

        MultiWheelState corrected = corr_(generated,
                                         state,
                                         delta,
                                         charts,
                                         out_drift,
                                         out_curvature,
                                         correction_mode_);
        return corrected;
    }

    // ---- Asset getters (lazy-built, reused)
    std::shared_ptr<const CoprimeChartAssets> coprime_chart(std::int64_t W) const {
        ContextKey key{ContextKind::CoprimeChart, W, 0};
        return cache_->get_or_build<CoprimeChartAssets>(key, [W]() -> std::shared_ptr<const CoprimeChartAssets> {
            return std::make_shared<CoprimeChartAssets>(W);
        });
    }

    std::shared_ptr<const TrigTableAssets> trig_table(std::int64_t W) const {
        ContextKey key{ContextKind::TrigTable, W, 0};
        return cache_->get_or_build<TrigTableAssets>(key, [W]() -> std::shared_ptr<const TrigTableAssets> {
            return std::make_shared<TrigTableAssets>(W);
        });
    }

    const MultiWheelMachine& machine() const noexcept { return *machine_; }

    // ---- Correction semantics introspection
    CorrectionMode correction_mode() const noexcept {
        return correction_mode_;
    }

    void set_correction_mode(CorrectionMode mode) noexcept {
        correction_mode_ = mode;
    }

private:
    // Build (once) a stable vector of chart pointers for each coarse->fine adjacent pair.
    // We store shared_ptrs to keep assets alive, and a parallel raw pointer vector for fast passing.
    const std::vector<const CoprimeChartAssets*>* coprime_charts_for_pairs() const {
        ensure_coprime_charts_built_();
        // If there are fewer than 2 levels, return nullptr: corrective op will fall back.
        if (chart_ptrs_.empty()) return nullptr;
        return &chart_ptrs_;
    }

    void ensure_coprime_charts_built_() const {
        // Thread-safe lazy initialization. Multiple concurrent callers of ctx.step()
        // will converge on exactly one build.
        std::call_once(charts_once_, [this]() {
            const std::size_t n = machine_->levels();

            std::vector<std::shared_ptr<const CoprimeChartAssets>> assets;
            std::vector<const CoprimeChartAssets*> ptrs;

            if (n > 1) {
                assets.reserve(n - 1);
                ptrs.reserve(n - 1);
                for (std::size_t coarse = 0; coarse + 1 < n; ++coarse) {
                    const std::int64_t Wc = machine_->effective_modulus(coarse);
                    auto asset = coprime_chart(Wc);
                    ptrs.push_back(asset.get());
                    assets.push_back(std::move(asset));
                }
            }

            // Publish in one move after fully building local vectors.
            chart_assets_ = std::move(assets);
            chart_ptrs_   = std::move(ptrs);
        });
    }
    const MultiWheelMachine* machine_;
    std::shared_ptr<ContextCache> cache_;

    CorrectionMode correction_mode_ = CorrectionMode::MeasureOnly;

    // reuse your existing operators
    mutable MultiWheelGenerativeOp gen_{};
    mutable MultiWheelCorrectiveOp corr_{};

    // Context-owned measurement semantics
    std::atomic<bool> use_coprime_charts_{true};

    // Cached per-pair charts (coarse index corresponds to pair coarse->coarse+1)
    mutable std::once_flag charts_once_;
    mutable std::vector<std::shared_ptr<const CoprimeChartAssets>> chart_assets_;
    mutable std::vector<const CoprimeChartAssets*> chart_ptrs_;
};

// --------------------------------------------------------
// CLAIM 6: SYZYGY-STYLE PAIRED WHEEL OPERATIONS
// --------------------------------------------------------
// A "syzygy" here is a coordinated update of two wheel levels,
// with an optional curvature-aware correction.
// This demonstrates how paired wheels can be coupled as an
// operator family building on the core fold–spin mechanism.
// --------------------------------------------------------
struct SyzygyResult {
    FoldState coarse_next;
    FoldState fine_next;
    std::int64_t curvature;
    std::int64_t drift;
};

struct SyzygyOp {
    const MultiWheelMachine* machine;
    std::size_t coarse_level;
    std::size_t fine_level;

    SyzygyResult operator()(const FoldState& coarse_state,
                            const FoldState& fine_state,
                            std::int64_t delta) const {
        if (!machine) {
            throw std::logic_error("SyzygyOp: null machine");
        }
        if (coarse_level >= machine->levels() || fine_level >= machine->levels()) {
            throw std::out_of_range("Wheel level index out of range");
        }
        if (coarse_level >= fine_level) {
            throw std::invalid_argument("coarse_level must be < fine_level for syzygy");
        }

        // Generative updates
        FoldState coarse_next = machine->fold_at_level(coarse_level, coarse_state, delta);
        FoldState fine_next   = machine->fold_at_level(fine_level,   fine_state,   delta);

        // Measurement
        std::int64_t curv = machine->curvature(coarse_level, fine_level,
                                               fine_state, delta);
        std::int64_t drift_val = machine->drift(coarse_level, fine_level,
                                                coarse_next,   fine_next);

        // Apply curvature using the *same* generative operator used everywhere else,
        // so residue/spin invariants are handled identically for positive/negative corrections.
        FoldState corrected_coarse = (curv != 0)
            ? machine->fold_at_level(coarse_level, coarse_next, curv)
            : coarse_next;

        return SyzygyResult{corrected_coarse, fine_next, curv, drift_val};
    }
};

// ------------------------------------------------------------
// DEMONSTRATION MAIN
// ------------------------------------------------------------
// In a patent context, this can appear as a "non-limiting example"
// of how the claimed operators may be used.
// Shows:
//   - CLAIM 1 core single-wheel fold–spin.
//   - CLAIM 2+ multi-wheel architecture via the context operator.
//   - CLAIM 6 syzygy-style paired wheel operations.
//   - CLAIM 7 sieve shadow map and CLAIM 8 FFT-like transform
//     as composite operators built on the same structure.
// ============================================================

int main() {
    try {
        // Helper: exact embedding of an integer into (spin,residue) for a given W.
        auto state_from_integer = [](std::int64_t n, std::int64_t W) -> FoldState {
            if (W <= 0) throw std::invalid_argument("state_from_integer requires positive W");
            std::int64_t r = n % W;
            if (r < 0) r += W;
            // Avoid signed overflow on (n - r) when n is near INT64_MIN.
            __int128 numer = static_cast<__int128>(n) - static_cast<__int128>(r);
            __int128 denom = static_cast<__int128>(W);
            __int128 s128  = numer / denom;

            // s is mathematically guaranteed to fit in int64 for int64 n and positive int64 W.
            return FoldState{static_cast<std::int64_t>(s128), r};
        };

        // "Full residue" curvature witness (no chart restriction).
        auto curvature_full_residue = [](const MultiWheelMachine& mw,
                                         std::size_t coarse_level,
                                         std::size_t fine_level,
                                         const FoldState& coarse_state,
                                         const FoldState& fine_state,
                                         std::int64_t delta) -> std::int64_t {
            if (coarse_level >= mw.levels() || fine_level >= mw.levels())
                throw std::out_of_range("curvature_full_residue: level index out of range");
            if (coarse_level >= fine_level)
                throw std::invalid_argument("curvature_full_residue: coarse_level must be < fine_level");

            std::int64_t Wc = mw.effective_modulus(coarse_level);

            std::int64_t r_before = mw.project_residue(fine_level, coarse_level, fine_state);
            FoldState coarse_before{0, r_before};
            FoldState coarse_after = mw.fold_at_level(coarse_level, coarse_before, delta);
            std::int64_t r_A = coarse_after.residue;

            FoldState fine_after = mw.fold_at_level(fine_level, fine_state, delta);
            std::int64_t r_B = mw.project_residue(fine_level, coarse_level, fine_after);

            std::int64_t c = r_B - r_A;
            if (c > Wc / 2) c -= Wc;
            else if (c <= -Wc / 2) c += Wc;
            return c;
        };

        // ------------------------------------------------------------
        // CLAIM 1: Core Fold–Spin (single wheel)
        // ------------------------------------------------------------
        std::cout << "=== Core Fold–Spin (single wheel) ===\n";
        FoldMachineCore core(30);
        FoldState s{0, 0};

        for (int i = 0; i < 5; ++i) {
            s = core.fold(s, 7);
            std::cout << "Step " << i
                      << " | spin=" << s.spin
                      << " residue=" << s.residue
                      << " n=" << core.reconstruct(s)
                      << "\n";
        }

        // ------------------------------------------------------------
        // Demo A: Representation switching
        // ------------------------------------------------------------
        std::cout << "\n=== Representation Switching: integer ↔ (spin,residue) ===\n";
        const std::int64_t n0 = 260;
        for (std::int64_t W : {30, 60, 210, 260}) {
            FoldMachineCore c(W);
            FoldState st = state_from_integer(n0, W);
            std::cout << "n=" << n0
                      << " in base W=" << W
                      << " -> (spin=" << st.spin << ", residue=" << st.residue << ")"
                      << " reconstruct=" << c.reconstruct(st)
                      << "\n";
        }

        // ------------------------------------------------------------
        // CLAIM 2+: Multi-wheel machine + NEW context (memoized assets)
        // ------------------------------------------------------------
        std::cout << "\n=== Multi-Wheel Machine with MultiWheelContext ===\n";

        MultiWheelMachine mw({30, 28}, /*require_nested=*/false);
        MultiWheelContext ctx(&mw);

        // Prebuild (or reuse) assets once.
        auto chart30 = ctx.coprime_chart(30);
        auto trig30  = ctx.trig_table(30);

        MultiWheelState state = mw.make_zero_state();

        const std::int64_t delta = 7;

        // ---- Context summary (stable, won't lie)
        auto correction_mode_to_string = [](CorrectionMode m) -> const char* {
            switch (m) {
                case CorrectionMode::MeasureOnly:   return "MeasureOnly";
                case CorrectionMode::PhysicalApply: return "PhysicalApply";
                default:                            return "Unknown";
            }
        };

        // If you later support multiple charts, add a real chart descriptor here.
        const char* chart_desc = "coprime_chart(W=30)";

        std::cout
            << "Context: correction_mode=" << correction_mode_to_string(ctx.correction_mode())
            << ", chart=" << chart_desc
            << ", delta_in=" << delta
            << "\n";

        // ---- Helpers
        auto fmt = [](const FoldState& s) {
            return "res=" + std::to_string(s.residue) + ", spin=" + std::to_string(s.spin);
        };

        auto first_or_zero = [](const std::vector<std::int64_t>& v) -> std::int64_t {
            return v.empty() ? 0 : v[0];
        };

        auto wrap_centered = [](std::int64_t x, std::int64_t mod) -> std::int64_t {
            if (mod <= 0) return x;
            x %= mod;
            if (x >  mod / 2) x -= mod;
            if (x <= -mod / 2) x += mod;
            return x;
        };

        // Print a header that defines meanings once.
        std::cout
            << "Fields:"
            << " delta_in= requested step"
            << " | curv_signal= chart-measured curvature at PRE boundary (diagnostic; may be nonzero even in MeasureOnly)"
            << " | curv_applied= integer-level correction beyond pure fold(delta_in)"
            << " | drift_signal= chart-measured drift at PRE boundary (diagnostic)"
            << " | drift_step= change in drift across the step (post-pre, wrapped)"
            << "\n";

        // Note: In MeasureOnly mode, curv_signal/drift_signal can be nonzero because they are chart diagnostics.
        // They do not imply the substrate was modified; only curv_applied indicates a physical correction was applied.

        for (int step = 0; step < 5; ++step) {
            const std::int64_t Wc = mw.effective_modulus(0);
            const std::int64_t Wf = mw.effective_modulus(1);

            // ---- PRE boundary states
            const FoldState coarse_pre = state.levels[0];
            const FoldState fine_pre   = state.levels[1];

            // ---- What the substrate would do with *only* delta (no correction)
            const FoldState coarse_expected_after_delta =
                mw.fold_at_level(0, coarse_pre, delta);

            // ---- Chart diagnostics/signals computed at PRE boundary
            const std::int64_t drift_pre =
                mw.drift(0, 1, coarse_pre, fine_pre, chart30.get());

            const std::int64_t curv_signal =
                mw.curvature(0, 1, fine_pre, delta, chart30.get());

            // ---- Step the machine (may or may not apply correction depending on context)
            std::vector<std::int64_t> drift_ctx_vec;
            std::vector<std::int64_t> curvature_ctx_vec;
            state = ctx.step(state, delta, &drift_ctx_vec, &curvature_ctx_vec);

            // ---- POST boundary states
            const FoldState& coarse_post = state.levels[0];
            const FoldState& fine_post   = state.levels[1];

            // ---- Chart post boundary drift and step delta
            const std::int64_t drift_post =
                mw.drift(0, 1, coarse_post, fine_post, chart30.get());

            const std::int64_t drift_step =
                wrap_centered(drift_post - drift_pre, Wc);

            // ---- “Applied” correction inferred from what actually changed
            // Important distinction:
            //
            // • curv_signal  : what the *chart* predicts at the PRE boundary
            //                  (a diagnostic / advisory measurement)
            //
            // • curv_applied : what the context actually caused beyond a pure
            //                  fold(delta_in) on the coarse wheel
            //
            // To avoid ambiguity about wrapping, we infer this at the *integer* level:
            //
            //   expected_n = reconstruct(coarse_expected_after_delta)
            //   actual_n   = reconstruct(coarse_post)
            //
            // The difference (actual_n - expected_n) is the true extra delta applied
            // by the context, independent of residue wrapping.
            //
            // NOTE:
            // In MeasureOnly mode, this should always be 0.
            // In PhysicalApply mode, this captures the real correction applied.
            //
            // This computation is context-proof: it does not assume *how* correction
            // is implemented internally (residue, spin, or both).
            //
            // We compute this with wide intermediates to avoid overflow in (spin*W + residue).
            const __int128 expected_n =
                static_cast<__int128>(coarse_expected_after_delta.spin) * static_cast<__int128>(Wc) +
                static_cast<__int128>(coarse_expected_after_delta.residue);

            const __int128 actual_n =
                static_cast<__int128>(coarse_post.spin) * static_cast<__int128>(Wc) +
                static_cast<__int128>(coarse_post.residue);

            const std::int64_t curv_applied =
                static_cast<std::int64_t>(actual_n - expected_n);

            // ---- Reconstructions (helpful but not semantics-defining)
            const std::int64_t n_coarse = mw.reconstruct_at_level(0, coarse_post);
            const std::int64_t n_fine   = mw.reconstruct_at_level(1, fine_post);

            // ---- Optional: what ctx.step reported (keep, but treat as “reported”, not “truth”)
            const std::int64_t drift_reported = first_or_zero(drift_ctx_vec);
            const std::int64_t curv_reported  = first_or_zero(curvature_ctx_vec);

            // ---- Print (stable meanings)
            std::cout
                << "Step " << step
                << " | coarse_pre("  << "W=" << Wc << ", " << fmt(coarse_pre) << ")"
                << " -> expected("   << fmt(coarse_expected_after_delta) << ")"
                << " -> coarse_post("<< fmt(coarse_post) << ")"
                << " | fine_post("   << "W=" << Wf << ", " << fmt(fine_post) << ")"
                << " | delta_in="    << delta
                << " | curv_signal=" << curv_signal
                << " | curv_applied="<< curv_applied
                << " | drift_pre="   << drift_pre
                << " | drift_post="  << drift_post
                << " | drift_step="  << drift_step
                << " | ctx_report(drift)=" << drift_reported
                << " | ctx_report(curv)="  << curv_reported
                << " | n@coarse="    << n_coarse
                << " | n@fine="      << n_fine
                << "\n";
        }

        // ------------------------------------------------------------
        // Demo B: Chart vs Substrate (using cached chart)
        // ------------------------------------------------------------
        std::cout << "\n=== Chart vs Substrate: Curvature(Full) vs Curvature(Coprime Chart) ===\n";
        {
            FoldState coarse = state_from_integer(0, 30);
            FoldState fine   = state_from_integer(0, 28);

            const std::int64_t delta = 7;
            for (int step = 0; step < 5; ++step) {
                std::int64_t c_full  = curvature_full_residue(mw, 0, 1, coarse, fine, delta);
                std::int64_t c_chart = mw.curvature(0, 1, fine, delta, chart30.get());

                std::cout << "Step " << step
                          << " | curvature_full=" << c_full
                          << " | curvature_chart=" << c_chart
                          << " | " << ((c_full == 0 && c_chart == 0) ? "OK"
                                      : (c_full == 0 ? "NOTE (chart-induced curvature)" : "WARNING"))
                          << "\n";

                coarse = mw.fold_at_level(0, coarse, delta);
                fine   = mw.fold_at_level(1, fine, delta);
            }
        }

        // -----------------------------
        // CLAIM 6: Syzygy operator demo
        // -----------------------------
        std::cout << "\n=== Syzygy Operator (paired wheels) ===\n";
        SyzygyOp syz{&mw, 0, 1};
        FoldState coarse_s{0, 0};
        FoldState fine_s{0, 0};
        for (int step = 0; step < 5; ++step) {
            SyzygyResult r = syz(coarse_s, fine_s, 7);
            coarse_s = r.coarse_next;
            fine_s   = r.fine_next;

            const std::int64_t Wc = mw.effective_modulus(0);
            const std::int64_t Wf = mw.effective_modulus(1);

            auto fmt = [](const FoldState& s) {
                return "res=" + std::to_string(s.residue) + ", spin=" + std::to_string(s.spin);
            };

            std::int64_t n_coarse = mw.reconstruct_at_level(0, coarse_s);
            std::int64_t n_fine   = mw.reconstruct_at_level(1, fine_s);

            std::cout << "Step " << step
                      << " | coarse(W=" << Wc << ", " << fmt(coarse_s) << ")"
                      << " | fine(W="   << Wf << ", " << fmt(fine_s)   << ")"
                      << " | n@coarse=" << n_coarse
                      << " | n@fine="   << n_fine
                      << " | drift=" << r.drift
                      << " | curvature=" << r.curvature
                      << "\n";
        }

        // ------------------------------------------------------------
        // CLAIM 7: Sieve shadow map
        // ------------------------------------------------------------
        std::cout << "\n=== Sieve Shadow Map at Level 0 (W=30) ===\n";
        std::vector<std::int64_t> primes = {2, 3, 5};
        auto shadow = mw.sieve_shadow_map(0, primes);
        std::cout << "Shadowed residues: ";
        for (std::size_t r = 0; r < shadow.size(); ++r) {
            if (shadow[r]) std::cout << r << " ";
        }
        std::cout << "\n";

        // ------------------------------------------------------------
        // CLAIM 8: FFT-like transform (using cached trig table)
        // ------------------------------------------------------------
        std::cout << "\n=== FFT-like Transform at Level 0 (W=30) ===\n";
        std::vector<std::int64_t> sample_residues = {0, 5, 10, 15};
        auto transformed = mw.fft_like_transform(0, sample_residues, trig30.get());
        for (std::size_t i = 0; i < transformed.size(); ++i) {
            std::cout << "r=" << sample_residues[i]
                      << " -> (cos=" << transformed[i].re
                      << ", sin=" << transformed[i].im << ")\n";
        }

    } catch (const std::exception& ex) {
        std::cerr << "Error: " << ex.what() << "\n";
        return 1;
    }
    return 0;
}
