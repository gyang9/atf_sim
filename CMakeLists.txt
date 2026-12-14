cmake_minimum_required(VERSION 3.16)
project(atf_sim)

find_package(Geant4 REQUIRED ui_all vis_all)
include(${Geant4_USE_FILE})

include_directories(${PROJECT_SOURCE_DIR}/include)
file(GLOB sources ${PROJECT_SOURCE_DIR}/src/*.cc)

add_executable(atf_sim atf_sim.cc ${sources})
target_link_libraries(atf_sim ${Geant4_LIBRARIES})

set_target_properties(atf_sim PROPERTIES RUNTIME_OUTPUT_DIRECTORY ${PROJECT_SOURCE_DIR}/build)
