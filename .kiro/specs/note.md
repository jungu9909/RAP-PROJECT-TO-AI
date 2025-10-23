목적 : .claude\skills 에 cdsview 타입별 파일 생성 스킬 추가
내용 : .claude\skills 에 스킬을 추가합니다. adt에서 인식 할수 있도록 C:\neo\sap_rap\ZEACCOUNTING\src\zea_core\zea_cmm 에 등록된 cdsview 타입별 생성된(필요한 파일들) 파일들을 확인 해야합니다.

-복잡하지만..결국.. 다음 task가 통합된 실행 task
.kiro\specs\budget\common-module-rap\[tasks-reorganized.md](http://tasks-reorganized.md/)

src/zea_core/zea_cmm/zbp_c_eacode000.clas.abap | 15 ++
src/zea_core/zea_cmm/zbp_c_eacode000.clas.xml | 18 ++
src/zea_core/zea_cmm/zbp_r_eacode000.clas.abap | 15 ++
.../zea_cmm/zbp_r_eacode000.clas.locals_imp.abap | 13 ++
src/zea_core/zea_cmm/zbp_r_eacode000.clas.xml | 18 ++
src/zea_core/zea_cmm/zc_eacode.bdef.asbdef | 20 +++
src/zea_core/zea_cmm/zc_eacode.bdef.xml | 39 ++++
src/zea_core/zea_cmm/zc_eacode.dcls.asdcls | 6 +
src/zea_core/zea_cmm/zc_eacode.dcls.xml | 15 ++
src/zea_core/zea_cmm/zc_eacode.ddls.asddls | 46 +++++
src/zea_core/zea_cmm/zc_eacode.ddls.baseinfo | 21 +++
src/zea_core/zea_cmm/zc_eacode.ddls.xml | 13 ++
src/zea_core/zea_cmm/zc_eacode.ddlx.asddlxs | 199 +++++++++++++++++++++
src/zea_core/zea_cmm/zc_eacode.ddlx.xml | 14 ++
src/zea_core/zea_cmm/zcode.nont.json | 11 ++
src/zea_core/zea_cmm/zcode.ront.json | 10 ++
.../zea_cmm/zeacode_d.tabl.xml} | 67 +++----
src/zea_core/zea_cmm/zr_eacode.bdef.asbdef | 54 ++++++
src/zea_core/zea_cmm/zr_eacode.bdef.xml | 39 ++++
src/zea_core/zea_cmm/zr_eacode.dcls.asdcls | 6 +
src/zea_core/zea_cmm/zr_eacode.dcls.xml | 15 ++
src/zea_core/zea_cmm/zr_eacode.ddls.asddls | 28 +++
src/zea_core/zea_cmm/zr_eacode.ddls.baseinfo | 19 ++
src/zea_core/zea_cmm/zr_eacode.ddls.xml | 13 ++
src/zea_core/zea_cmm/zui_code_o4.srvb.xml | 48 +++++
src/zea_core/zea_cmm/zui_code_o4.srvd.srvdsrv | 11 ++
src/zea_core/zea_cmm/zui_code_o4.srvd.xml | 19 ++
.../zea_cmm/zui_code_o4_0001_g4ba.sco2.xml | 17 ++
33 files changed, 815 insertions(+), 512 deletions(-)
delete mode 100644 src/zea_cmm/zea_file.tabl.xml
delete mode 100644 src/zea_cmm/zea_fiscal_year.tabl.xml
delete mode 100644 src/zea_cmm/zea_log.tabl.xml
delete mode 100644 src/zea_cmm/zea_setting.tabl.xml
create mode 100644 src/zea_core/zea_cmm/0bcf1d06d047a889b461207a243966ht.sush.xml
create mode 100644 src/zea_core/zea_cmm/zbp_c_eacode000.clas.abap
create mode 100644 src/zea_core/zea_cmm/zbp_c_eacode000.clas.xml
create mode 100644 src/zea_core/zea_cmm/zbp_r_eacode000.clas.abap
create mode 100644 src/zea_core/zea_cmm/zbp_r_eacode000.clas.locals_imp.abap
create mode 100644 src/zea_core/zea_cmm/zbp_r_eacode000.clas.xml
create mode 100644 src/zea_core/zea_cmm/zc_eacode.bdef.asbdef
create mode 100644 src/zea_core/zea_cmm/zc_eacode.bdef.xml
create mode 100644 src/zea_core/zea_cmm/zc_eacode.dcls.asdcls
create mode 100644 src/zea_core/zea_cmm/zc_eacode.dcls.xml
create mode 100644 src/zea_core/zea_cmm/zc_eacode.ddls.asddls
create mode 100644 src/zea_core/zea_cmm/zc_eacode.ddls.baseinfo
create mode 100644 src/zea_core/zea_cmm/zc_eacode.ddls.xml
create mode 100644 src/zea_core/zea_cmm/zc_eacode.ddlx.asddlxs
create mode 100644 src/zea_core/zea_cmm/zc_eacode.ddlx.xml
create mode 100644 src/zea_core/zea_cmm/zcode.nont.json
create mode 100644 src/zea_core/zea_cmm/zcode.ront.json
rename src/{zea_cmm/zea_code.tabl.xml => zea_core/zea_cmm/zeacode_d.tabl.xml} (66%)
create mode 100644 src/zea_core/zea_cmm/zr_eacode.bdef.asbdef
create mode 100644 src/zea_core/zea_cmm/zr_eacode.bdef.xml
create mode 100644 src/zea_core/zea_cmm/zr_eacode.dcls.asdcls
create mode 100644 src/zea_core/zea_cmm/zr_eacode.dcls.xml
create mode 100644 src/zea_core/zea_cmm/zr_eacode.ddls.asddls
create mode 100644 src/zea_core/zea_cmm/zr_eacode.ddls.baseinfo
create mode 100644 src/zea_core/zea_cmm/zr_eacode.ddls.xml
create mode 100644 src/zea_core/zea_cmm/zui_code_o4.srvb.xml
create mode 100644 src/zea_core/zea_cmm/zui_code_o4.srvd.srvdsrv
create mode 100644 src/zea_core/zea_cmm/zui_code_o4.srvd.xml
create mode 100644 src/zea_core/zea_cmm/zui_code_o4_0001_g4ba.sco2.xml

목적 : 데이터 엘리먼트 생성시 Field Labels 작성 추가.
현재 작성된 설계 :.kiro\specs\budget
내용 : Short, Medium, Long, Heading 을 적절히 제안해서 작성

요청작업 : 권한모듈 스팩을 통합하고 요구사항, 설계를 개선사항을 포함하여 task를 순서대로 재작성한다.
내용 : 기본 요구사항, 설계, task를 기본설정, 개선 task를 task에 병합
.kiro\specs\budget\authority-module-rap

요청작업-완료 : 조직모듈 스팩을 통합하고 요구사항, 설계를 개선사항을 포함하여 task를 순서대로 재작성한다.
내용 : 기본 요구사항, 설계, task를 기본설정, 개선 task를 task에 병합
.kiro\specs\budget\sap-rap-organization-module

요청작업-완료 : 공통모듈 스팩을 통합하고 요구사항, 설계, task를 순서대로 재작성한다.
내용 : 기본 요구사항, 설계, task를 기본설정, 개선 task를 task에 병합

프로젝트를 새롭게 처음부터 해야한다면 [공통모듈 도메인 및 데이터 엘리먼트 생성] 부터 처음 부터 시작한다면 .kiro\specs\budget\common-module-rap\tasks-reorganized.md 의 순서대로 하면 되는것인가?

# task 3 :

목적 : 혼자 작업하기 때문에 "병렬 실행"이 아니라 "의존성 순서대로 효율적 실행 해야한다.
내용 : 작업중 .kiro\specs\budget\SOLO_EXECUTION_PLAN.md

- 단독 개발자 실행 계획: 공통모듈 우선 → 조직 → 권한 ## 문서 정보
- **현재 상황**: 공통모듈 작업 중 - **총 예상 기간**: 약 3-4주

# task 2 :

목적 : 권한 모듈 설계 검토 및 보안

- 상태 : 완료
- 이력 : .specstory\2025-10\2025-10-23.md
  요청 내용 :

- 예산관리시스템 을 위해 사전에 설계 내역을 참고 하여 긴밀한 관계를 유지 해야한다.
- 적절한 Value Help구성이 되어있는지 확인.
- 목적에 부함되는 적절한 fiori element type 사용하고 설계가 되어 있는지 확인한다.
  참고 : .kiro\specs\fiori_element_type.md

  ☐ Fiori Element Type 참고 문서 읽기
  ☐ Budget 설계문서들 파악
  ☐ 현재 프로젝트의 CDS Views 및 Metadata Extensions 파악
  ☐ 설계문서와 실제 구현 간 의존성 분석
  ☐ Value Help 구성 검토
  ☐ Fiori Element Type 적절성 검토
  ☐ 검토 결과 및 개선 사항 정리
  ☐ 권한 모듈 설계 검토 개선사항 requirements.md 작성
  ☐ 권한 모듈 설계 검토 개선사항 design.md 작성
  ☐ 권한 모듈 설계 검토 개선사항 tasks.md 작성

# task 1 :

- 상태 : 완료
- 이력 : .specstory\2025-10\2025-10-23.md

목적 : 조직 모듈 설계 검토 및 보안
요청 내용 :

- 사용을 시작하고 superpowers로 설계되어 있는 보안하고 싶다.
- 적절한 Value Help구성이 되어있는지 확인.
- 목적에 부함되는 적절한 fiori element type 사용하고 설계가 되어 있는지 확인한다.
  참고 : .kiro\specs\fiori_element_type.md
- 작업을 계속 진행합니다.
  --작성중 파일 : .kiro\specs\budget\sap-rap-organization-module\IMPROVEMENTS.md
  ☐ Fiori Element Type 참고 문서 읽기
  ☐ Budget 설계문서들 파악
  ☐ 현재 프로젝트의 CDS Views 및 Metadata Extensions 파악
  ☐ 설계문서와 실제 구현 간 의존성 분석
  ☐ Value Help 구성 검토
  ☐ Fiori Element Type 적절성 검토
  ☐ 검토 결과 및 개선 사항 정리
  ☐ 조직 모듈 설계 검토 개선사항 requirements.md 작성
  ☐ 조직 모듈 설계 검토 개선사항 design.md 작성
  ☐ 조직 모듈 설계 검토 개선사항 tasks.md 작성
