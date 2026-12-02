// Reuses the original JHU ProgressTrack data contract.
export interface Section { key: string; label: string; pages: { page: number; label: string }[] }
export const sections: Section[] = [
  { key: 'vision', label: 'Vision', pages: [
    {page:1,label:'Title'}, {page:2,label:'Owner'}, {page:3,label:'Story'}, {page:4,label:'Two loops'}]},
  { key: 'steps', label: 'Steps', pages: [
    {page:5,label:'Before/after'}, {page:6,label:'Contract'}, {page:7,label:'Athlete'}, {page:8,label:'E2E case'}]},
  { key: 'news', label: 'News', pages: [
    {page:9,label:'Ge-169'}, {page:10,label:'Cu2'}, {page:11,label:'Scoring'}, {page:12,label:'Run'},
    {page:13,label:'Intake'}, {page:14,label:'Status'}, {page:15,label:'AutoMat'}, {page:16,label:'Timeout'}]},
  { key: 'next', label: 'Roadmap', pages: [
    {page:17,label:'Friction'}, {page:18,label:'Rubric'}, {page:19,label:'Envelope'}, {page:20,label:'Holdout'},
    {page:21,label:'Contribution'}, {page:22,label:'Roadmap'}]},
  { key: 'discuss', label: 'Discuss', pages: [{page:23,label:'Decisions'}]},
  { key: 'appendix', label: 'Appendix', pages: [
    {page:24,label:'Force MAE'}, {page:25,label:'Curve checks'}, {page:26,label:'Runbook'}, {page:27,label:'Sources'}]},
]
