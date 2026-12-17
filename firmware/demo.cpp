#include "display.hpp"
#include <chrono>
#include <iostream>
#include <thread>

int main(int argc, char** argv) {
    const std::string_view target = argc > 1 ? argv[1] : "1.048596";
    if (argc > 2 || wl::worldline(target)[1] == 0) {
        std::cerr << "Usage: worldline [1.048596]\n";
        return 2;
    }
    using namespace std::chrono;
    const auto start = steady_clock::now();
    for (;;) {
        const auto ms = duration_cast<milliseconds>(steady_clock::now() - start).count();
        const auto pins = wl::jump(target, ms, 0x1048596);
        std::cout << "\rWL-001    ";
        for (auto p : pins) {
            std::cout << (p == 2 ? '.' : char('0' + (p - 2) % 10));
        }
        std::cout << std::flush;
        if (ms >= wl::last_stop_ms) {
            std::cout << "\nV1-V8    ";
            for (auto p : pins) std::cout << ' ' << int(p);
            std::cout << '\n';
            return 0;
        }
        std::this_thread::sleep_for(milliseconds(20));
    }
}
