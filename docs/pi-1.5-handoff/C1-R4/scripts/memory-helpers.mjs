import { GCProfiler, getHeapStatistics, setFlagsFromString } from "node:v8";
import { runInNewContext } from "node:vm";
setFlagsFromString("--expose-gc");
const gc = runInNewContext("gc");
export async function collectGarbage() {
    for(let round = 0; round < 4; round++){
        await new Promise((resolve)=>setImmediate(resolve));
        gc();
    }
}
export async function allocatedBytes(run) {
    gc();
    const profiler = new GCProfiler();
    profiler.start();
    const before = getHeapStatistics().used_heap_size;
    await run();
    const after = getHeapStatistics().used_heap_size;
    const { statistics } = profiler.stop();
    let freed = 0;
    for (const collection of statistics){
        freed += collection.beforeGC.heapStatistics.usedHeapSize - collection.afterGC.heapStatistics.usedHeapSize;
    }
    return after - before + freed;
}
export async function isCollected(reference) {
    await collectGarbage();
    return reference.deref() === undefined;
}
