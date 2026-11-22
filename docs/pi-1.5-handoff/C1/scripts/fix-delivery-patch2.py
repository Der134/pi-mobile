from run import *
shutil.copyfile(OUT/'patches/C1-v1-stable-partial-tool-results.patch',OUT/'patches/C1-second-unapplied.patch')
p=ROOT/'prepare-delivery.py';s=p.read_text(encoding='utf-8');s=s.replace("diff+='diff --git a/'+rel+' b/'+rel+'\\n';diff+=", "diff+='diff --git a/'+rel+' b/'+rel+'\\n'+('new file mode 100644\\n' if not before else '');diff+=").replace("'c1-patch-final-'+action","'c1-patch-verified-'+action");p.write_text(s,encoding='utf-8')
