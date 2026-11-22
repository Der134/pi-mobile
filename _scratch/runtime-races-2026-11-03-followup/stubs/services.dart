import 'dart:async';
class MethodCall { MethodCall(this.method, this.arguments); final String method; final dynamic arguments; }
class MethodChannel {
  const MethodChannel(this.name);
  final String name;
  static String nativeDir = '';
  static bool foreground = false;
  static Completer<void>? foregroundGate;
  static Completer<void>? nativeGate;
  static Completer<void>? nativeReached;
  Future<T?> invokeMethod<T>(String method, [dynamic arguments]) async {
    if (method == 'nativeLibraryDir') {
      nativeReached?.complete();
      if (nativeGate != null) await nativeGate!.future;
      return nativeDir as T;
    }
    if (method == 'startForeground') { final gate = foregroundGate; if (gate != null) await gate.future; foreground = true; return true as T; }
    if (method == 'stopForeground') { foreground = false; return true as T; }
    return null;
  }
  void setMethodCallHandler(Future<dynamic> Function(MethodCall)? handler) {}
}
