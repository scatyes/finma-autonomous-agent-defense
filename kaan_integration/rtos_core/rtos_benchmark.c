/* KAAN x FINMA RTOS Kernel - 100,000 Packet Deterministic Stress & Latency Benchmark */
#include <stdio.h>
#include <time.h>
#include "kaan_finma_rtos.c"

int main(void) {
    const int ITERATIONS = 100000;
    IcdPacket_t samples[4] = {
        {1, PART_DAL_B_MISSION_CORE, false, 1.004, 1.000, 0.99, false, true}, /* Normal */
        {2, PART_DAL_B_MISSION_CORE, false, 1.045, 1.000, 0.62, false, true}, /* Spoof */
        {3, PART_DAL_A_FLIGHT_CTRL,  true,  1.001, 1.000, 0.98, false, true}, /* DAL-A Attack */
        {4, PART_DAL_B_MISSION_CORE, false, 1.002, 1.000, 0.95, true,  true}  /* Link Loss */
    };

    int approved = 0, quarantined = 0;
    clock_t start = clock();

    for (int i = 0; i < ITERATIONS; i++) {
        FlightMode_t mode = (i % 2 == 0) ? MODE_MANNED : MODE_UNMANNED_6TH_GEN;
        RtosDecision_t res = kaan_finma_evaluate_rtos(mode, &samples[i % 4]);
        if (res.verdict == VERDICT_APPROVED) approved++;
        else quarantined++;
    }

    clock_t end = clock();
    double total_ms = ((double)(end - start) / CLOCKS_PER_SEC) * 1000.0;
    double per_pkt_us = (total_ms * 1000.0) / ITERATIONS;

    printf("=== KAAN RTOS C CEKIRDEGI DETERMINIZM & HIZ RAPORU ===\n");
    printf("Islenen Toplam Paket : %d\n", ITERATIONS);
    printf("Onaylanan / Karantina: %d / %d\n", approved, quarantined);
    printf("Toplam Sure          : %.3f ms\n", total_ms);
    printf("Paket Basina Gecikme : %.4f mikrosaniye (WCET Hedefi: < 1000 us)\n", per_pkt_us);
    return 0;
}