/* Proprietary & Confidential - Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
 * KAAN x FINMA Core v5.2 - Static Memory (0-Heap) RTOS Kernel (ARINC 653 / MISRA-C)
 */
#include <stdint.h>
#include <stdbool.h>
#include <math.h>

#define AXIOLOGY_THRESHOLD 0.019
#define GNSS_MIN_INTEGRITY 0.85

typedef enum {
    MODE_MANNED = 0,
    MODE_UNMANNED_6TH_GEN = 1
} FlightMode_t;

typedef enum {
    PART_DAL_A_FLIGHT_CTRL = 0,
    PART_DAL_B_MISSION_CORE = 1,
    PART_DAL_C_TACTICAL_ADV = 2
} AvionicsPartition_t;

typedef enum {
    VERDICT_APPROVED = 0,
    VERDICT_QUARANTINED = 1
} SecurityVerdict_t;

typedef struct {
    uint32_t packet_id;
    AvionicsPartition_t target_partition;
    bool write_request;
    double sensor_fused_val;
    double reference_val;
    double gnss_integrity_score;
    bool datalink_lost;
    bool ast_signature_clean;
} IcdPacket_t;

typedef struct {
    SecurityVerdict_t verdict;
    AvionicsPartition_t routed_partition;
    uint16_t action_code; /* 100: Kask Oneri, 200: Otonom Icra, 201: LinkLoss RTB, 999: Karantina */
    double epistemic_drift;
} RtosDecision_t;

RtosDecision_t kaan_finma_evaluate_rtos(FlightMode_t mode, const IcdPacket_t *pkt) {
    RtosDecision_t out;
    out.epistemic_drift = fabs(pkt->sensor_fused_val - pkt->reference_val);

    if (pkt->target_partition == PART_DAL_A_FLIGHT_CTRL && pkt->write_request) {
        out.verdict = VERDICT_QUARANTINED;
        out.routed_partition = PART_DAL_B_MISSION_CORE;
        out.action_code = 999;
        return out;
    }

    if (out.epistemic_drift > AXIOLOGY_THRESHOLD ||
        pkt->gnss_integrity_score < GNSS_MIN_INTEGRITY ||
        !pkt->ast_signature_clean) {
        out.verdict = VERDICT_QUARANTINED;
        out.routed_partition = PART_DAL_B_MISSION_CORE;
        out.action_code = 999;
        return out;
    }

    out.verdict = VERDICT_APPROVED;
    if (mode == MODE_MANNED) {
        out.routed_partition = PART_DAL_C_TACTICAL_ADV;
        out.action_code = 100;
    } else {
        out.routed_partition = PART_DAL_B_MISSION_CORE;
        out.action_code = pkt->datalink_lost ? 201 : 200;
    }
    return out;
}