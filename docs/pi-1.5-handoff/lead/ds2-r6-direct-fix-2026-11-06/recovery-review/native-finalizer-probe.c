__declspec(dllexport) void mark_finalized(void *token) {
  *(volatile int *)token = 1;
}
