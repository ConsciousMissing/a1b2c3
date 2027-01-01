#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <mutex>
#include <thread>

struct RealityState {
    double x;
    double y;
    double theta;
    double vx;
    double omega;
    double pitch_deg;
    double roll_deg;
    double arousal;
    bool estop_active;
    uint64_t tick_count;
};

class ContinuousNCCEngine {
public:
    ContinuousNCCEngine(double hz = 20.0) : dt_(1.0 / hz), running_(false) {
        state_ = {0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.2, false, 0};
    }
    ~ContinuousNCCEngine() { stop(); }

    void start() {
        if (running_.exchange(true)) return;
        worker_ = std::thread(&ContinuousNCCEngine::loop, this);
    }

    void stop() {
        if (!running_.exchange(false)) return;
        if (worker_.joinable()) worker_.join();
    }

    void ingest(double vx, double omega, double pitch, double roll, bool estop) {
        std::lock_guard<std::mutex> lock(mtx_);
        if (estop || std::abs(pitch) > 25.0 || std::abs(roll) > 25.0) {
            state_.estop_active = true;
            state_.vx = 0.0;
            state_.omega = 0.0;
            state_.arousal = 1.0;
        } else {
            state_.estop_active = false;
            double surprise = std::abs(vx - state_.vx) + std::abs(pitch - state_.pitch_deg) * 0.05;
            state_.vx = 0.7 * state_.vx + 0.3 * vx;
            state_.omega = 0.7 * state_.omega + 0.3 * omega;
            state_.arousal = std::fmin(1.0, std::fmax(0.1, state_.arousal * 0.95 + surprise * 0.2));
        }
        state_.pitch_deg = pitch;
        state_.roll_deg = roll;
    }

    RealityState snapshot() {
        std::lock_guard<std::mutex> lock(mtx_);
        return state_;
    }

private:
    void loop() {
        auto interval = std::chrono::duration<double>(dt_);
        while (running_.load()) {
            auto t0 = std::chrono::steady_clock::now();
            {
                std::lock_guard<std::mutex> lock(mtx_);
                if (!state_.estop_active) {
                    state_.theta += state_.omega * dt_;
                    state_.x += state_.vx * std::cos(state_.theta) * dt_;
                    state_.y += state_.vx * std::sin(state_.theta) * dt_;
                }
                state_.tick_count++;
            }
            std::this_thread::sleep_until(t0 + interval);
        }
    }

    double dt_;
    std::atomic<bool> running_;
    std::thread worker_;
    std::mutex mtx_;
    RealityState state_;
};

extern "C" {
    ContinuousNCCEngine* ncc_create(double hz) { return new ContinuousNCCEngine(hz); }
    void ncc_start(ContinuousNCCEngine* e) { if (e) e->start(); }
    void ncc_stop(ContinuousNCCEngine* e) { if (e) e->stop(); }
    void ncc_ingest(ContinuousNCCEngine* e, double vx, double w, double p, double r, bool estop) {
        if (e) e->ingest(vx, w, p, r, estop);
    }
    RealityState ncc_snapshot(ContinuousNCCEngine* e) {
        return e ? e->snapshot() : RealityState{};
    }
}

int main() {
    ContinuousNCCEngine engine(20.0);
    engine.start();
    engine.ingest(0.5, 0.1, 2.0, -1.0, false);
    std::this_thread::sleep_for(std::chrono::milliseconds(250));
    RealityState s = engine.snapshot();
    std::cout << "Ticks: " << s.tick_count << " | Pose: (" << s.x << ", " << s.y
              << ") | Arousal: " << s.arousal << " | E-Stop: " << s.estop_active << "\n";
    engine.stop();
    return 0;
}
