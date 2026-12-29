[app]
title = Med
package.name = med
package.domain = org.med
source.dir = .
source.include_exts = py,json,png,jpg,kv
version = 0.1
requirements = python3,kivy==2.3.0,arabic-reshaper,python-bidi
orientation = portrait
fullscreen = 0
window.title = Med
android.api = 34
android.minapi = 21
android.archs = arm64-v8a, armeabi-v7a
android.permissions = INTERNET
[buildozer]
log_level = 2
warn_on_root = 1
