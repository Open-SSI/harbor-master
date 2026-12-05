// Reuses the original JHU ProgressTrack data contract.
export interface Section { key: string; label: string; pages: { page: number; label: string }[] }
export const sections: Section[] = [
  { key: 'vision', label: 'Vision', pages: [
    {page:1,label:'Title'}, {page:2,label:'Owner'}, {page:3,label:'Two loops'}]},
  { key: 'steps', label: 'Steps', pages: [
    {page:4,label:'Before/after'}, {page:5,label:'Contract'}, {page:6,label:'E2E case'},
    {page:7,label:'Scientific outputs'}, {page:8,label:'Scoring'}, {page:9,label:'Trial setup'}]},
  { key: 'news', label: 'News', pages: [
    {page:10,label:'Pilot results'}, {page:11,label:'AutoMat'}]},
  { key: 'next', label: 'Roadmap', pages: [
    {page:12,label:'Friction'}, {page:13,label:'Admission'}, {page:14,label:'Envelope'},
    {page:15,label:'Holdout'}, {page:16,label:'Contribution'}, {page:17,label:'Roadmap'}]},
  { key: 'discuss', label: 'Discuss', pages: [{page:18,label:'Decisions'}]},
  { key: 'appendix', label: 'Appendix', pages: [
    {page:19,label:'Force MAE'}, {page:20,label:'Curve checks'}, {page:21,label:'Runbook'}, {page:22,label:'Sources'}]},
]
