import 'dart:io';
import 'dart:convert';
Future<void> main(List<String> args) async {
 if(args.contains('once')){stdout.writeln('[]');return;}
 var session='';
 await for(final line in stdin.transform(utf8.decoder).transform(const LineSplitter())) {
  final c=jsonDecode(line) as Map;
  final type=c['type'];
  if(type=='abort')continue;
  if(type=='prompt')throw StateError('Model calls forbidden');
  if(type=='switch_session')session=c['sessionPath'];
  File('child-state-$pid.json').writeAsStringSync(jsonEncode({'session':session,'processCwd':Directory.current.path,'command':type}));
  final data= type=='get_state'?{'sessionFile':session,'model':{'id':'fixed','provider':'local'}}:type=='get_entries'?{'entries':[]}:type=='get_commands'?{'commands':[]}:{};
  stdout.writeln(jsonEncode({'type':'response','id':c['id'],'success':true,'data':data}));await stdout.flush();
 }
}
