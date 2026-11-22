import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
// Uses the already pinned transitive platform interface only to isolate the support directory.
// ignore: depend_on_referenced_packages
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import '../../lib/engine_service.dart';
import '../../lib/settings_manager.dart';
import '../runtime/settings_override.dart';

class ProbePaths extends PathProviderPlatform {
  String path = '';
  @override Future<String> getApplicationSupportPath() async => path;
}
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final paths=ProbePaths();
  final root=Platform.environment['C1_R2_SUPPORT']!;
  final evidence=Directory(Platform.environment['C1_R2_EVIDENCE']!)..createSync(recursive:true);
  PathProviderPlatform.instance=paths;
  EngineService.debugSettingsTransactionOverride = passthroughSettingsTransaction;
  tearDownAll(() => EngineService.debugSettingsTransactionOverride = null);
  for (final bom in [false,true]) {
    test('actual SettingsManager ${bom ? "BOM" : "plain"} write and refusal paths', () async {
      paths.path='$root/${bom ? "bom" : "plain"}';
      final home=Directory('${paths.path}/pihome')..createSync(recursive:true);
      final project=Directory('${paths.path}/project/.pi')..createSync(recursive:true);
      final originalCwd=Directory.current.path;Directory.current=project.parent;addTearDown(()=>Directory.current=originalCwd);
      final prefix=bom ? '\ufeff' : '';
      final values=<String,dynamic>{
        'settings.json':{'unknown':{'keep':'SETTINGS'},'powerline':{'enabled':true},'compaction':{'reserveTokens':8192,'other':'retain'}},
        'models.json':{'unknown':{'keep':'MODELS'},'providers':{'probe':{'baseUrl':'http://127.0.0.1:1/old','headers':{'X-Probe':'fake'},'models':[{'id':'fixed'}],'other':'retain'},'untouched':{'other':'retain'}}},
        'auth.json':{'probe':{'type':'api_key','key':'C1-R2-FAKE-INITIAL'},'untouched':{'type':'api_key','key':'C1-R2-FAKE-OTHER','other':'retain'}},
        'mcp.json':{'unknown':{'keep':'MCP'},'mcpServers':{'remote':{'url':'http://127.0.0.1:1/mcp','env':{'C1_FAKE':'yes'},'headers':{'X-Probe':'fake'},'other':'retain','exposure':'direct'},'command':{'command':'C1-FAKE-COMMAND','args':['fixed'],'env':{'C1_FAKE':'yes'},'other':'retain'},'override':{'exposure':'direct','other':'retain'}}},
      };
      for(final entry in values.entries) {
        File('${home.path}/${entry.key}').writeAsStringSync('$prefix${const JsonEncoder.withIndent('  ').convert(entry.value)}\n');
        File('${project.path}/${entry.key}').writeAsStringSync(prefix+jsonEncode({'readOnlySentinel':entry.key}));
      }
      final argsFile=File('${paths.path}/engine_args.json')..writeAsStringSync(prefix+jsonEncode({'unknown':'ARGS','env':{'keep':'yes'}}));
      final sentinels={for(final f in project.listSync().whereType<File>()) f.path:f.readAsBytesSync()};
      final manager=SettingsManager.instance;
      var step=0;
      Future<void> capture(String action) async {
        final folder=Directory('${evidence.path}/${bom ? "bom" : "plain"}/${(step++).toString().padLeft(3,'0')}-$action')..createSync(recursive:true);
        for(final f in [...home.listSync().whereType<File>(),argsFile]) { if(f.existsSync()) f.copySync('${folder.path}/${f.uri.pathSegments.last}'); }
        for(final entry in sentinels.entries) { expect(File(entry.key).readAsBytesSync(),entry.value,reason:'project changed: ${entry.key}'); }
        File('${folder.path}/operation.json').writeAsStringSync(jsonEncode({'entry':'SettingsManager.instance.$action','cwd':Directory.current.path,'projectFilesUnchanged':true,'allCredentials':'generated fake fixture, never user data'}));
      }
      await capture('initial');
      expect((await manager.readSettings())['unknown'],{'keep':'SETTINGS'});
      await manager.writeSettings({'temperature':0.4});await capture('writeSettings');
      await manager.setNested('compaction','enabled',true);await capture('setNested');
      expect((await manager.readSettings())['compaction'],{'reserveTokens':8192,'other':'retain','enabled':true});
      await Future.wait([manager.setValue('concurrentA',1),manager.setNested('compaction','concurrentB',2)]);await capture('concurrent-settings');expect(await manager.getValue('concurrentA'),1);expect((await manager.readSettings())['compaction']['concurrentB'],2);
      await manager.setValue('temperature',null);await capture('removeValue');
      expect((await manager.readSettings()).containsKey('temperature'),false);
      expect((await manager.readSettings())['powerline'],{'enabled':true});
      await manager.setEngineFlag('--offline',true);await capture('setEngineFlag');
      expect((await manager.engineArgs())['unknown'],'ARGS');
      for(final mode in ['direct','deferred','hidden','codemode']) {
        await manager.setMcpExposure('remote',mode);await capture('exposure-$mode');
        final j=jsonDecode(File('${home.path}/mcp.json').readAsStringSync());
        final remote=j['mcpServers']['remote'];
        expect(remote['url'],'http://127.0.0.1:1/mcp');expect(remote['env'],{'C1_FAKE':'yes'});expect(remote['headers'],{'X-Probe':'fake'});expect(remote['other'],'retain');
        expect(remote['exposure'],mode=='codemode'?null:mode);
        expect(j['unknown'],{'keep':'MCP'});
      }
      await manager.setMcpExposure('override','codemode');await capture('override-codemode');
      expect(jsonDecode(File('${home.path}/mcp.json').readAsStringSync())['mcpServers']['override']['exposure'],'codemode');
      for(final mode in ['direct','deferred','hidden','codemode']) { await manager.setMcpToolExposure('remote','echo*',mode);await capture('tool-$mode');expect((await manager.mcpEntries())['remote']!.toolExposure['echo*'],mode); }
      await manager.setMcpToolExposure('remote','echo*',null);await capture('removeToolOverride');
      expect(jsonDecode(File('${home.path}/mcp.json').readAsStringSync())['mcpServers']['remote'].containsKey('toolExposure'),false);
      await manager.setMcpExposure('remote','codemode-deferred');await capture('canonicalAlias');
      expect(jsonDecode(File('${home.path}/mcp.json').readAsStringSync())['mcpServers']['remote'].containsKey('exposure'),false);
      for(final call in <Future<void> Function()>[()=>manager.setMcpExposure('remote','invalid'),()=>manager.setMcpExposure('absent','direct'),()=>manager.setMcpToolExposure('remote','','direct'),()=>manager.setMcpToolExposure('remote','echo','invalid')]) {
        final f=File('${home.path}/mcp.json'),before=f.readAsBytesSync();await expectLater(call(),throwsArgumentError);expect(f.readAsBytesSync(),before);await capture('reject-invalid');
      }
      await manager.saveProviderCredential('probe','C1-R2-FAKE-NEW',baseUrl:'http://127.0.0.1:1/new',extraEnv:{'C1_FAKE':'yes','empty':' '});await capture('saveCredentialAndRoute');
      final models=jsonDecode(File('${home.path}/models.json').readAsStringSync());
      expect(models['unknown'],{'keep':'MODELS'});expect(models['providers']['probe']['headers'],{'X-Probe':'fake'});expect(models['providers']['probe']['models'],[{'id':'fixed'}]);expect(models['providers']['probe']['other'],'retain');expect(models['providers']['probe']['baseUrl'],'http://127.0.0.1:1/new');
      expect(jsonDecode(File('${home.path}/auth.json').readAsStringSync())['untouched'],values['auth.json']['untouched']);
      await manager.deleteProviderCredential('probe');await capture('deleteCredentialAndRoute');
      expect((await manager.configuredProviders())['probe'],null);
      expect(jsonDecode(File('${home.path}/models.json').readAsStringSync())['providers']['probe']['other'],'retain');
      // Actual parser failure must leave bytes untouched, and the queue must recover afterwards.
      for(final filename in ['settings.json','mcp.json','models.json','auth.json']) {
        final file=File('${home.path}/$filename'),valid=file.readAsBytesSync();
        final malformed=utf8.encode('{ C1 malformed $filename');file.writeAsBytesSync(malformed);
        final operation=switch(filename){'settings.json'=>()=>manager.setValue('x',1),'mcp.json'=>()=>manager.setMcpExposure('remote','hidden'),'models.json'=>()=>manager.saveProviderCredential('probe','C1-R2-FAKE',baseUrl:'http://127.0.0.1:1/new'),_=>()=>manager.saveProviderCredential('probe','C1-R2-FAKE')};
        await expectLater(operation(),throwsA(anyOf(isA<ConfigCorruptException>(),isA<CredentialPartialFailure>())));
        expect(file.readAsBytesSync(),malformed);await capture('refuse-$filename');
        expect(home.listSync().whereType<File>().where((f)=>f.uri.pathSegments.last.startsWith('$filename.corrupt-')).any((f)=>base64Encode(f.readAsBytesSync())==base64Encode(malformed)),true);
        file.writeAsBytesSync(valid);await capture('restore-fixture-$filename');
      }
      await manager.setValue('recovered',true);expect(await manager.getValue('recovered'),true);await capture('recovered');
    });
  }
}
