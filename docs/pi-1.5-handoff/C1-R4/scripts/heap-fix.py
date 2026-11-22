import pathlib
r=pathlib.Path(__file__).parent;s=(r/'error-heap.mjs').read_text(encoding='utf-8-sig').replace('return result.diagnostics','return result.diagnostics?.[0]?.details');s=s.replace("error-heap-'+mode", "error-heap-details-'+mode");(r/'error-heap-details.mjs').write_text(s,encoding='utf8')
