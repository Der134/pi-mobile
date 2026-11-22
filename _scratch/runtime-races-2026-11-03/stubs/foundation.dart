typedef VoidCallback = void Function();
class ValueNotifier<T> {
  ValueNotifier(this._value);
  T _value;
  final _listeners = <VoidCallback>[];
  T get value => _value;
  set value(T v) { if (_value == v) return; _value = v; for (final f in [..._listeners]) { f(); } }
  void addListener(VoidCallback f) => _listeners.add(f);
  void removeListener(VoidCallback f) => _listeners.remove(f);
  void dispose() => _listeners.clear();
}
void debugPrint(String? s) { print(s); }
