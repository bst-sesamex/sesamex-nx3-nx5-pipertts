cmake_minimum_required(VERSION 3.15)
project(piper_tts_deploy VERSION 0.0.1)

# Common setup
include("${CMAKE_CURRENT_SOURCE_DIR}/tools/cmake/common_setup.cmake")

add_executable(piper-tts-infer ${sources})
# No stdc++fs: avoid libbsnnrt 0.13.0 GCC 8 std::filesystem symbol conflict.
target_link_libraries(piper-tts-infer ${BSNN_LIB} ${BSRPC_LIB} pthread dl)
target_link_options(piper-tts-infer PRIVATE $<$<CONFIG:Release>:-s>)

install(TARGETS piper-tts-infer DESTINATION ${CMAKE_CURRENT_SOURCE_DIR}/prebuild/app)
