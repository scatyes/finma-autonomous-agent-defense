cmake_minimum_required(VERSION 3.13)

# Kart modeline gore degistirilebilir: pico, pico_w, pico2, pico2_w
if(NOT DEFINED PICO_BOARD)
    set(PICO_BOARD pico)
endif()

include(pico_sdk_import.cmake)

project(kaan_finma_pico_hil C CXX ASM)
set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)

pico_sdk_init()

set(ROOT_DIR ${CMAKE_CURRENT_LIST_DIR}/../..)
set(RTOS_DIR ${CMAKE_CURRENT_LIST_DIR}/../rtos_core)

add_executable(kaan_finma_pico_hil
    pico_hil_main.c
    ${ROOT_DIR}/kaan_core_skeleton.c
    ${ROOT_DIR}/kaan_rcs_budget.c
    ${RTOS_DIR}/avionics_bus_decoder.c
    ${RTOS_DIR}/kaan_rtos_unified.c
    ${RTOS_DIR}/wingman_swarm_rtos.c
    ${RTOS_DIR}/kaan_rtos_mission_loop.c
    ${RTOS_DIR}/kaan_rtos_fdr_audit.c
)

target_include_directories(kaan_finma_pico_hil PRIVATE
    ${ROOT_DIR}
    ${RTOS_DIR}
)

target_compile_options(kaan_finma_pico_hil PRIVATE -Wall -Wextra -Werror)

pico_enable_stdio_usb(kaan_finma_pico_hil 1)
pico_enable_stdio_uart(kaan_finma_pico_hil 0)

target_link_libraries(kaan_finma_pico_hil
    pico_stdlib
    hardware_timer
    hardware_gpio
)

pico_add_extra_outputs(kaan_finma_pico_hil)
