#include "kaan_health_quorum.h"

int kaan_eval_health_quorum(const kaan_quorum_input_t *in, kaan_quorum_result_t *out) {
    uint8_t votes = 0U;
    if ((in == 0) || (out == 0)) { return -1; }
    if (in->rcs_milli <= KAAN_QUORUM_MAX_RCS) { votes += 1U; }
    if (in->ew_milli >= KAAN_QUORUM_MIN_EW) { votes += 1U; }
    if (in->fuel_pct >= KAAN_QUORUM_MIN_FUEL) { votes += 1U; }
    out->votes = votes;
    out->quorum_met = (votes >= KAAN_QUORUM_MIN_VOTE) ? 1U : 0U;
    return 0;
}
