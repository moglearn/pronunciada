cmake_minimum_required(VERSION 3.28 FATAL_ERROR)

# A one-screen iPhone app that times the C++ core on recordings packed into it
# (docs/CPP_PHONE_MEASUREMENT.md). Generate an Xcode project:
#
#   cmake -S cpp/ios-bench -B build-ios -G Xcode -DCMAKE_SYSTEM_NAME=iOS \
#       -DONNXRUNTIME_XCFRAMEWORK=<onnxruntime.xcframework> -DBENCH_DATA=<folder>
#
# BENCH_DATA holds model.q4.onnx, pronunciada-en.bin and clips/NNN.wav with
# clips/NNN.json (16 kHz mono recordings and their pronunciada-target files).
project(PronunciadaBench LANGUAGES C CXX OBJCXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_OSX_DEPLOYMENT_TARGET 15.0)

if(NOT ONNXRUNTIME_XCFRAMEWORK OR NOT BENCH_DATA)
  message(FATAL_ERROR "Pass -DONNXRUNTIME_XCFRAMEWORK=... and -DBENCH_DATA=...")
endif()

set(CPP ${CMAKE_CURRENT_SOURCE_DIR}/..)
list(APPEND CMAKE_MODULE_PATH ${CPP}/cmake)
include(kaldi-native-fbank)

file(GLOB core ${CPP}/pronunciada/csrc/pronunciation-*.cc)
file(GLOB clips ${BENCH_DATA}/clips/*)
set(data ${BENCH_DATA}/model.q4.onnx ${BENCH_DATA}/pronunciada-en.bin)

add_executable(PronunciadaBench MACOSX_BUNDLE
  main.mm
  ${CPP}/pronunciada/csrc/pronunciada-score.cc
  ${CPP}/pronunciada/csrc/wave-reader.cc
  ${core} ${data} ${clips})

set_source_files_properties(${data} PROPERTIES MACOSX_PACKAGE_LOCATION Resources)
set_source_files_properties(${clips} PROPERTIES MACOSX_PACKAGE_LOCATION Resources/clips)
# the command-line tool's entry point, called from the app
set_source_files_properties(${CPP}/pronunciada/csrc/pronunciada-score.cc
  PROPERTIES COMPILE_DEFINITIONS "main=pronunciada_score_main")

target_include_directories(PronunciadaBench PRIVATE ${CPP}
  ${ONNXRUNTIME_XCFRAMEWORK}/ios-arm64/onnxruntime.framework/Headers)
target_compile_options(PronunciadaBench PRIVATE -ffp-contract=off)
target_compile_definitions(PronunciadaBench PRIVATE PRONUNCIADA_USE_ACCELERATE=1 ACCELERATE_NEW_LAPACK)
target_link_libraries(PronunciadaBench PRIVATE kaldi-native-fbank-core
  ${ONNXRUNTIME_XCFRAMEWORK}
  "-framework Accelerate" "-framework UIKit" "-framework Foundation" "-framework CoreML")

set_target_properties(PronunciadaBench PROPERTIES
  MACOSX_BUNDLE_GUI_IDENTIFIER "dev.pronunciada.bench"
  MACOSX_BUNDLE_BUNDLE_NAME "Pronunciada Bench"
  MACOSX_BUNDLE_BUNDLE_VERSION "1"
  MACOSX_BUNDLE_SHORT_VERSION_STRING "1.0"
  XCODE_ATTRIBUTE_PRODUCT_BUNDLE_IDENTIFIER "dev.pronunciada.bench"
  XCODE_ATTRIBUTE_TARGETED_DEVICE_FAMILY "1,2"
  XCODE_ATTRIBUTE_GENERATE_INFOPLIST_FILE "YES"
  XCODE_ATTRIBUTE_INFOPLIST_KEY_UILaunchScreen_Generation "YES"
  XCODE_ATTRIBUTE_INFOPLIST_KEY_UIApplicationSceneManifest_Generation "YES"
  XCODE_ATTRIBUTE_CODE_SIGN_STYLE "Automatic")
