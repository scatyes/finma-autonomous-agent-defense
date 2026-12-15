#ifndef KAAN_SENSOR_FUSION_H
#define KAAN_SENSOR_FUSION_H

#include <stdint.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

#define FUSION_TAU_RISK_MILLI 19U
#define FUSION_OK 0
#define FUSION_ERR_NULL -1
#define FUSION_ERR_NO_TRACK -2
#define FUSION_ERR_SPOOF_RISK -3

typedef enum {
    SENSOR_MURAD_AESA = 1,
    SENSOR_KARAT_IRST = 2,
    SENSOR_TOYGUN_EOTS = 3
} kaan_sensor_kind_t;

typedef struct {
    kaan_sensor_kind_t kind;
    bool valid;
    int32_t az_mdeg;
    int32_t el_mdeg;
    uint16_t conf_milli;
} kaan_sensor_obs_t;

typedef struct {
    int32_t fused_az_mdeg;
    int32_t fused_el_mdeg;
    uint16_t trust_milli;
    uint16_t risk_milli;
    uint8_t active_sources;
    bool passive_only;
    bool finma_approved;
    int32_t status_code;
} kaan_fused_track_t;

int fuse_kaan_sensors(
    bool emcon_silent,
    const kaan_sensor_obs_t *murad,
    const kaan_sensor_obs_t *karat,
    const kaan_sensor_obs_t *toygun,
    kaan_fused_track_t *out_track
);

#ifdef __cplusplus
}
#endif

#endif