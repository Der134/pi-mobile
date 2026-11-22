import 'dart:convert';
import 'dart:io';
import '../../lib/chat_reducer.dart';
void check(bool value,String message){if(!value)throw StateError(message);}
void main(List<String> args){
  final folder=args.isEmpty?Directory.fromUri(Platform.script.resolve('fixtures/c1r2-multi/')):Directory(args.single);
  final metadata=jsonDecode(File('${folder.path}/manifest.json').readAsStringSync()) as Map;
  var cases=0;
  for(final reverse in [false,true]){
    final reducer=ChatReducer();final previous=<String,String>{};
    for(final mode in ['success','error','abort']){
      final file=File('${folder.path}/$mode.rpc.jsonl.gz');
      final frames=const LineSplitter().convert(utf8.decode(gzip.decode(file.readAsBytesSync()))).where((s)=>s.isNotEmpty).map((s)=>jsonDecode(s) as Map<String,dynamic>).toList();
      check(frames.isNotEmpty,'empty actual trace');
      final starts=frames.where((e)=>e['type']=='tool_execution_start').toList();
      check(starts.length==3,'three actual tool starts required');
      final ids=starts.map((e)=>e['toolCallId'] as String).toSet();check(ids.length==3,'distinct ids required');
      if(reverse){for(final id in ids){final a=frames.indexWhere((e)=>e['type']=='tool_execution_end'&&e['toolCallId']==id);final b=frames.indexWhere((e)=>e['type']=='message_end'&&e['message']?['role']=='toolResult'&&e['message']?['toolCallId']==id);if(a>=0&&b>=0){final temp=frames[a];frames[a]=frames[b];frames[b]=temp;}}}
      final lastPartial=<String,String>{};final updateCounts=<String,int>{};
      for(var i=0;i<frames.length;i++){
        final e=frames[i];reducer.handleEvent(e);
        if(e['type']=='tool_execution_update'){
          final id=e['toolCallId'] as String;lastPartial[id]=reducer.contentText(e['partialResult']['content']);updateCounts[id]=(updateCounts[id]??0)+1;
          final tool=reducer.msgs.expand((m)=>m.blocks).singleWhere((b)=>b.kind=='tool'&&b.id==id);
          check(tool.output==lastPartial[id],'$mode/$id latest partial must replace previous');check(tool.images.length==1,'$mode/$id partial image must not accumulate');check(tool.partialToolResult,'$mode/$id partial flag missing');
        }
        if(mode=='abort'&&i+1==metadata[mode]['abortAfterEventCount'])reducer.markRunningToolsAborted();
      }
      check(updateCounts.length==3&&updateCounts.values.every((n)=>n>=2),'each actual tool must have repeated partials');
      final tools=reducer.msgs.expand((m)=>m.blocks).where((b)=>b.kind=='tool').toList();
      for(final id in ids){
        final matches=tools.where((b)=>b.id==id).toList();check(matches.length==1,'$mode/$id unique card: ${matches.length}');final tool=matches.single;final label=id.substring(id.length-1);
        check(tool.toolName=='c1_multi','tool name changed');check(!tool.runningTool&&!tool.partialToolResult,'$mode/$id terminal flags not cleared');check(tool.seconds?.isNotEmpty==true,'$mode/$id missing elapsed');check(tool.images.length==1,'$mode/$id image lost/duplicated');
        if(mode=='abort'||mode=='error'&&label=='B'){check(tool.output.contains(lastPartial[id]!),'$mode/$id partial text lost');}else{check(tool.output.contains('FINAL-$label')&&!tool.output.contains('partial-'),'success must replace partial text for $id');}
        check(tool.aborted==(mode=='abort'),'$mode/$id abort attribution');previous[id]=tool.output;
      }
      for(final entry in previous.entries){final tool=tools.singleWhere((b)=>b.id==entry.key);check(tool.output==entry.value,'output moved between same-name ids');}
      cases++;print('PASS $mode ${reverse?"captured-terminal-pairs-reversed":"actual-order"}');
    }
  }
  check(cases==6,'missing multi-tool replay cases');print('multi-tool actual-frame cases=$cases');
}
