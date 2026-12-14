#include <stdio.h>
#include <time.h>
#include "wingman_swarm_rtos.h"

int main(void) {
    rtos_wingman_node_t fleet[3] = {
        { 1U, ROLE_SEAD_SUPPRESSION, 82U, 90U, 950U, 995U }, /* KIZILELMA-01 */
        { 2U, ROLE_ISR_RECON,        90U, 100U, 980U, 996U }, /* ANKA-3-02 */
        { 3U, ROLE_SEAD_SUPPRESSION, 100U, 100U, 990U, 720U } /* SPOOFED-03 */
    };
    rtos_swarm_order_t order;
    clock_t start, end;
    uint32_t iter;

    start = clock();
    for (iter = 0U; iter < 100000U; iter++) {
        int rc = rtos_assign_swarm_task(ROLE_SEAD_SUPPRESSION, fleet, 3U, &order);
        if (rc != SWARM_OK || order.assigned_unit_id != 1U || !order.finma_approved) {
            printf("FAIL at iter %u\n", iter);
            return 1;
        }
    }
    end = clock();

    double elapsed_ms = ((double)(end - start) / (double)CLOCKS_PER_SEC) * 1000.0;
    printf("RTOS Swarm Consensus 100,000 cycles PASS | Assigned Unit: %u | Risk: %u/1000 | Time: %.2f ms\n",
           order.assigned_unit_id, order.risk_milli, elapsed_ms);
    return 0;
}