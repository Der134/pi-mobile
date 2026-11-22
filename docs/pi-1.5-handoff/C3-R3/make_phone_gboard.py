import pathlib
out=pathlib.Path(__file__).parent
s=(out/'phone_c1_owned.py').read_text(encoding='utf8').replace("'phone-c1-owned'","'phone-c1-ime'")
needle=" tap('',cls='android.widget.EditText')\n guard();call(['shell','input','text','C1_R2%ssuccess'])\n nodes=ui('prompt-after-input')"
replace=""" # Switch only the enabled IME, remember and restore the original in finally.
 original_ime=(DEV/'ime-before.txt').read_text(encoding='utf8').strip()
 gboard='com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME'
 if gboard not in text(['shell','ime','list','-s']):raise RuntimeError('Gboard not available')
 call(['shell','ime','set',gboard])
 if text(['shell','settings','get','secure','default_input_method']).strip()!=gboard:raise RuntimeError('IME switch did not take effect')
 tap('',cls='android.widget.EditText')
 guard();call(['shell','input','text','C1_R2%ssuccess'])
 nodes=ui('prompt-before-commit')
 edits=[n for n in nodes if n.attrib.get('class')=='android.widget.EditText' and n.attrib.get('focused')=='true']
 if len(edits)!=1:raise RuntimeError('composer not uniquely focused')
 if edits[0].attrib.get('text','').strip()!='C1_R2 success':
  guard();call(['shell','input','keyevent','62'])
 nodes=ui('prompt-after-input')"""
if needle not in s:raise RuntimeError('prompt code not found')
s=s.replace(needle,replace)
needle2=" try:\n  (DEV/'ime-after.txt').write_text"
replace2=""" try:
  if (DEV/'ime-before.txt').exists():
   wanted=(DEV/'ime-before.txt').read_text(encoding='utf8').strip()
   current_ime=text(['shell','settings','get','secure','default_input_method'],required=False).strip()
   if current_ime!=wanted:call(['shell','ime','set',wanted])
   restored=text(['shell','settings','get','secure','default_input_method']).strip()
   (DEV/'ime-restore-result.txt').write_text(restored,encoding='utf8')
   if restored!=wanted:raise RuntimeError('IME restore mismatch')
 except Exception as e:
  failed=True;(DEV/'ime-restore-error.txt').write_text(repr(e),encoding='utf8')
 try:
  (DEV/'ime-after.txt').write_text"""
if needle2 not in s:raise RuntimeError('cleanup code not found')
s=s.replace(needle2,replace2)
(out/'phone_c1_ime.py').write_text(s,encoding='utf8')
n=(out/'phone_owned_notification.py').read_text(encoding='utf8').replace("'phone-c1-owned'","'phone-c1-ime'")
(out/'phone_ime_notification.py').write_text(n,encoding='utf8')
cl=(out/'cleanup_owned_device_temp.py').read_text(encoding='utf8').replace("'phone-c1-owned'","'phone-c1-owned','phone-c1-ime'")
(out/'cleanup_ime_temp.py').write_text(cl,encoding='utf8')
