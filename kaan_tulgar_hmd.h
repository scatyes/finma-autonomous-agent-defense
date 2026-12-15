#ifndef KAAN_TULGAR_HMD_H
#define KAAN_TULGAR_HMD_H
#include <stdint.h>
#include <stdbool.h>
#define HMD_TAU_RISK_MILLI 19U
#define HMD_MIN_TRUST_MILLI 985U
#define HMD_FOV_HALF_MDEG 20000
#define HMD_OK 0
#define HMD_ERR_NULL -1
#define HMD_ERR_OUT_OF_FOV -2
typedef enum {
    SYM_SUPPRESSED = 0,
    SYM_FRIENDLY = 1,
    SYM_VERIFIED_THREAT = 2,
    SYM_SPOOF_ALERT = 3
} tulgar_sym_t;
typedef struct {
    uint16_t track_id;
    int32_t rel_az_mdeg;
    int32_t rel_el_mdeg;
    bool hostile;
    uint8_t threat_level;
    uint16_t trust_milli;
    uint16_t risk_milli;
} tulgar_track_t;
typedef struct {
    uint16_t track_id;
    tulgar_sym_t symbology;
    uint8_t priority;
    bool finma_verified;
    int32_t status_code;
} tulgar_cue_t;
int filter_tulgar_cue(const tulgar_track_t *trk, tulgar_cue_t *out_cue);
#endif
