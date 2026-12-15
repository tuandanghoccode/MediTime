#pragma once
// Tạo settings.local.h bên cạnh tệp này để cấu hình mạng riêng.
#if __has_include("settings.local.h")
#include "settings.local.h"
#endif
#ifndef HOME_SSID
#define HOME_SSID ""
#endif
#ifndef HOME_PASSWORD
#define HOME_PASSWORD ""
#endif
#ifndef CONFIRM_BUTTON
#define CONFIRM_BUTTON 0
#endif
