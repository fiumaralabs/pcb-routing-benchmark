import json,subprocess
from pathlib import Path
src='review/report.json'
digest=subprocess.check_output(['ratemypcb','digest',src],text=True).strip()
categories=[];actions=[]
def summarise(key,desc,*refs):
 categories.append(dict(categoryId=key,summary=desc,evidenceRefs=list(refs)))
def action(title,desc,*refs):
 actions.append(dict(priority=len(actions)+1,title=title,rationale=desc,evidenceRefs=list(refs)))
summarise('design-integrity','KiCad 10.0.5 completed native DRC with zero findings on the refilled board. Its PCB API counted 126 named nets. The static reader reported zero nets, so use the native check for connectivity.','project-rules','source-structure','native-drc')
summarise('fabrication','The basic minimum checks passed. The bundled JLCPCB preset covers two layers. Six-layer impedance, castellations and the five filled and capped vias at U5 need process confirmation.','global-minimums','profile','profile-drc','drill-data')
summarise('bom','The supplied 78 rows include 13 DNP sites and J20 carrier copper. Of 64 fitted components, 51 lack an exact MPN. Manufacturer fields are absent. U3 uses a provisional land pattern.','bom-structure','bom-unknown-references','bom-manufacturer-coverage','bom-mpn-coverage')
summarise('assembly','All 12 references flagged by the static reader are optional sites. The KiCad position export matches all 78 footprints. Each flagged capacitor has two separate stencil apertures in the independent paste plot. Select the population before stencil release.','placement-board-mismatch','placement-structure','solder-paste-configuration','pad-fabrication-layers')
summarise('supply-chain','Lifecycle, current stock, minimum quantities, lead times, prices and approved alternatives were not checked.','supply-snapshot')
summarise('evidence-coverage','This review covers layout and design data. It lacks a qualified six-layer preset, CAM sign-off and supplier evidence. No manufacturing approval is implied.','native-drc','package-gerbers','drill-data','profile-drc','supply-snapshot')
action('Confirm the provisional U3 land pattern','Check the module revision, pad map and stencil against the manufacturer drawing before ordering. U3 occupies most of the available assembly area.','bom-structure','source-structure','pad-fabrication-layers')
action('Confirm the six-layer fabrication process','Check the specified stack, controlled-impedance coupon, plated half-holes and filled, capped U5 vias with the intended fabricator. The design review excludes CAM sign-off.','profile','profile-drc','drill-data','package-gerbers')
action('Prepare variant-specific purchasing and assembly files','Supply exact part identities for fitted items, exclude copper J20 from placement and resolve the 13 optional footprints for the target stencil. Review sources and availability before purchase.','bom-manufacturer-coverage','bom-mpn-coverage','placement-board-mismatch','solder-paste-configuration','supply-snapshot')
a=dict(assessmentSchemaVersion='1.0',reportDigest=digest,rating=8,disposition='revise',verdict='Confirm the provisional modem footprint',verdictEvidenceRefs=['bom-structure','source-structure','native-drc','profile-drc'],rationale='The native layout passes the project checks. Engineering judgment reserves release pending confirmation of the provisional U3 package, six-layer process and population-specific purchasing data.',categorySummaries=categories,actions=actions,questions=[])
Path('review/assessment.json').write_text(json.dumps(a,indent=2)+'\n')
