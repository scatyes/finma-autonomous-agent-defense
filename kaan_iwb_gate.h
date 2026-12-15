#ifndef KAAN_IWB_GATE_H
#define KAAN_IWB_GATE_H
#include <stdint.h>
#include <stdbool.h>
#define IWB_TAU_RISK_MILLI 19U
#define IWB_MIN_TRUST_MILLI 985U
#define IWB_MAX_DOOR_OPEN_MS 1800U
#define IWB_MAX_RCS_DELTA_MILLI 250U
#define IWB_OK 0
#define IWB_ERR_NULL -1
#define IWB_ERR_EMPTY -2
#define IWB_ERR_NO_LOCK -3
#define IWB_ERR_RISK_GATE -4
#define IWB_ERR_RCS_BUDGET -5
typedef enum {
    WPN_GOKDOGAN = 1,
    WPN_BOZDOGAN = 2,
    WPN_GOKHAN = 3,
    WPN_SOM_J = 4
} kaan_weapon_t;
typedef struct {
    uint8_t bay_id;
    kaan_weapon_t weapon;
    bool loaded;
    bool target_locked;
    uint16_t trust_milli;
    uint16_t risk_milli;
    uint16_t door_open_ms;
    uint16_t rcs_delta_milli;
} kaan_iwb_cmd_t;
typedef struct {
    bool open_door;
    bool release_weapon;
    uint8_t bay_id;
    kaan_weapon_t weapon;
    uint16_t door_open_ms;
    bool finma_approved;
    int32_t status_code;
} kaan_iwb_decision_t;
int evaluate_iwb_release(
    const kaan_iwb_cmd_t *cmd,
    kaan_iwb_decision_t *out_dec
);
#endif