import { it } from 'vitest'
import { deepStrictEqual, equal, ok } from 'node:assert/strict'
import { DatabaseSync } from 'node:sqlite'
import { join } from 'node:path'
import { existsSync, writeFileSync } from 'node:fs'
import { openDb, migrate, MIGRATIONS } from '../app/main/db'
import { setTerm, saveCourse } from '../app/main/db/timetable'
import { TodoService } from '../app/main/todo'
import { RescheduleService } from '../app/main/reschedule'
import { proposalLines } from '@shared/reschedule'

const thu = '2026-10-22', fri = '2026-10-23'
function event(title: string, date: string, start: string, end: string) {
  return {kind:'add_event' as const,event:{title,date,start,end}}
}
const sports = event('运动会',fri,'07:00','17:30')
const cases = {
  A: event('班会',thu,'19:30','20:00'),
  B: event('社团招新',fri,'07:00','10:00'),
  C: event('晚自习',thu,'19:30','23:00')
}
const tables = 'task schedule_block event course_override daily_reduction routine settings term period_config course course_slot reminder risk_alert chat_message chat_summary chat_card memory'.split(' ').sort()

// Read only committed business data, including empty tables and composite keys.
function snapshot(file: string) {
  const reader = new DatabaseSync(file, {readOnly:true})
  const records: Record<string,unknown> = {}
  try {
    reader.exec('BEGIN')
    const names = reader.prepare("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name").all().map(r=>r.name)
    deepStrictEqual([...names], tables)
    for (const name of tables) {
      const fields = reader.prepare('PRAGMA table_info('+name+')').all()
      const keys = fields.filter(x=>Number(x.pk)>0).sort((a,b)=>Number(a.pk)-Number(b.pk)).map(x=>String(x.name))
      ok(keys.length)
      const rows = reader.prepare('SELECT * FROM '+name+' ORDER BY '+keys.join(',')).all()
      records[name]={columns:fields.map(x=>x.name), keys, rows}
    }
    reader.exec('COMMIT')
    return records
  } finally { reader.close() }
}

for (const [key, input] of Object.entries(cases)) {
  it('独立采集 '+key+' '+input.event.title, () => {
    const file = join(process.env.GSD_USER_DATA!,key+'.sqlite')
    const write = (phase:string, obj:unknown) => writeFileSync(join(process.env.GSD_EVIDENCE_DIR!,key+'-'+phase+'.json'),JSON.stringify(obj,null,2),{flag:'wx'})
    ok(!existsSync(file))
    const db = openDb(file)
    const actions:unknown[] = []
    let time = '15:58'
    const clock = () => new Date(thu+'T'+time+':00')
    try {
      migrate(db,MIGRATIONS)
      equal(db.version(),10)
      const term = {date:thu,week:8}
      setTerm(db,term)
      const courses = [
        ['高等数学','1-16周','A203'],['计算机网络','2-16周(双)','B305'],['大学物理实验','1-8,10-16周','实验楼402']
      ].map(([name,weeksText,room],i)=>({name,teacher:'',slots:[{weekday:4,startPeriod:1+i*2,endPeriod:2+i*2,weeksText,room}]}))
      courses.forEach(c=>saveCourse(db,c))
      const todo = new TodoService({db,clock,emit:e=>actions.push({time,emitted:e})})
      const service = new RescheduleService({db,clock,todo})
      const record = (phase:string,extra:object={})=>{
        const committed = snapshot(file)
        const view = todo.today()
        const afterRead = snapshot(file)
        write(phase,{phase,time,committed,view,afterRead,...extra})
        deepStrictEqual(committed,afterRead,'reading today changed the business state')
      }
      const blocks = () => db.all('SELECT t.title,b.date,b.start_min,b.end_min FROM schedule_block b JOIN task t ON b.task_id=t.id ORDER BY b.date,b.start_min').map(x=>[x.title,x.date,x.start_min,x.end_min])
      const task = {title:'实验报告',kind:'homework' as const,deadline:{date:fri,time:'18:00'},estimateMin:120,splittable:true}
      const daily = {title:'背单词',kind:'daily' as const,estimateMin:25,preferred:'morning' as const}
      const work = {title:'数据结构作业',kind:'homework' as const,deadline:{date:'2026-10-24',time:'12:00'},estimateMin:90,splittable:true}
      write('input',{term,courses,task,input,time,precondition:key==='C'?sports:key==='B'?[daily,work]:null,zone:Intl.DateTimeFormat().resolvedOptions().timeZone})
      todo.saveTask(task)
      const original = [['实验报告',thu,970,1030],['实验报告',thu,1170,1230]]
      record('initial')
      deepStrictEqual(blocks(),original)
      time = key==='B'?'21:00':'18:00'
      if (key==='B') {
        todo.saveTask(daily)
        todo.saveTask(work)
      } else if(key==='C') {
        const pre = service.propose(sports)
        equal(pre.needsConfirm,false)
        const applied = service.confirm(pre.id)
        write('precondition',{pre,applied})
        equal(applied.ok,true)
      }
      record('T0')
      if (key==='B') {
        deepStrictEqual(blocks().filter(b=>b[1]===fri),[['背单词',fri,430,455],['数据结构作业',fri,490,550]])
      } else deepStrictEqual(blocks(),original)
      deepStrictEqual(db.all('SELECT title,date,start_time,end_time FROM event').map(r=>Object.values(r)),key==='C'?[['运动会',fri,'07:00','17:30']]:[])
      const proposal = service.propose(input)
      record('T1',{proposal,card:proposalLines(proposal)})
      const confirmed = service.confirm(proposal.id)
      record('T2',{confirmed})
      equal(confirmed.ok,true)
      const rerun = todo.replan()
      record('T3',{rerun})
      const durable = snapshot(file)
      db.close()
      const reopened = openDb(file)
      try {
        migrate(reopened,MIGRATIONS)
        const persisted = snapshot(file)
        deepStrictEqual(persisted,durable,'reopening changed committed rows')
        write('restart',{tables:Object.keys(persisted),same:true,version:reopened.version()})
      } finally {reopened.close()}
    } finally {
      write('events',actions)
    }
  })
}