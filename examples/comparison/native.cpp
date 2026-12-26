// Build this optional adapter with the headers and C sources in the comparison guide.
// The executable reads two two-dimensional fronts from standard input.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
#include <pareto/front.h>

extern "C" {
double gd(double*, double*, size_t, size_t, size_t);
double igd(double*, double*, size_t, size_t, size_t);
double eps(double*, double*, size_t, size_t, size_t);
void incr_gd(double*, double*, double*, size_t, size_t, size_t);
void incr_igd(double*, double*, double*, size_t, size_t, size_t);
void fast_incr_eps(double*, double*, double*, size_t, size_t, size_t);
}

int main() {
    using Front = pareto::front<double, 2, int>;
    Front a, r;
    int n, m;
    if (!(std::cin >> n >> m) || n != 4 || m != 6) return 1;
    std::vector<double> x(2*n), y(2*m);
    for (double &v : x) if (!(std::cin >> v)) return 1;
    for (double &v : y) if (!(std::cin >> v)) return 1;
    for (int i = 0; i < n; ++i) a(x[2*i], x[2*i+1]) = i;
    for (int i = 0; i < m; ++i) r(y[2*i], y[2*i+1]) = i;

    std::cout << std::setprecision(16);
    std::cout << a.gd(r) << ' ' << a.igd(r) << ' ' << a.hausdorff(r) << ' '
              << a.hypervolume({10, 10}) << ' ' << a.uniformity() << ' '
              << a.average_distance() << ' ' << a.average_nearest_distance(1) << ' '
              << a.average_crowding_distance() << ' ' << a.coverage(r) << ' '
              << a.direct_conflict(0, 1) << ' ' << a.maxmin_conflict(0, 1) << ' '
              << a.conflict(0, 1) << ' ' << a.igd_plus(r) << ' ' << a.std_gd(r) << '\n';
    std::cout << gd(x.data(), y.data(), n, m, 2) << ' '
              << igd(x.data(), y.data(), n, m, 2) << ' '
              << eps(x.data(), y.data(), n, m, 2) << '\n';
    for (auto fn : {incr_gd, incr_igd, fast_incr_eps}) {
        std::vector<double> result(n, 0.0);
        fn(result.data(), x.data(), y.data(), n, m, 2);
        for (auto value : result) std::cout << value << ' ';
        std::cout << '\n';
    }
}
