"""Regenerate source-derived handover appendices; never reads the live DB."""
from pathlib import Path
import argparse,ast,re,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from autoshift5 import models as m
from validator.catalog import RULES
from scripts.audit_project import module_graph


def cell(value):return str(value).replace('|','\\|').replace('\n',' ')


def replace_section(path,marker,body):
    text=path.read_text(encoding='utf-8').split(marker)[0]+marker+'\n\n'+body.rstrip()+'\n'
    path.write_text(text,encoding='utf-8',newline='\n')


def schema():
    descriptions={
        'input_state':'Bộ đếm CAS workspace, bản ghi ID 1; không đại diện cho mọi loại hiệu lực đầu vào.',
        'employees':'Hồ sơ định danh toàn cục; lịch tháng dùng MonthlySetting và hiệu lực đã chụp.',
        'employee_permissions':'Các khoảng cấp quyền từng ca; tổng hợp theo ngày, không tạo bản sao cho mỗi tháng.',
        'admin_support_defaults':'Quyền hỗ trợ mặc định theo người, chỉ lưu khi khai báo.',
        'admin_support_exceptions':'Ngoại lệ đóng từ-ngày/đến-ngày; không cho quyền mâu thuẫn chồng lấn.',
        'work_codes':'Danh mục mã/FK và công cơ bản, đối chiếu định nghĩa dùng chung.',
        'shift_types':'Tên/định danh ba ca; giờ ca thuộc cấu hình RuleProfile, không nằm ở đây.',
        'rule_profiles':'Cấu hình phiên bản bất biến của tháng, kèm chính sách kiểm tra giờ phi ca.',
        'annual_plans':'Nhóm tháng theo kế hoạch năm, giả định và trạng thái khóa nền.',
        'annual_revisions':'Revision V0, nguồn/run/ngày hiệu lực/lý do và đầy đủ bản đồ tháng → version bất biến.',
        'overtime_policy':'Policy thêm giờ hiện hành; không tự sửa công cơ bản/công chuẩn.',
        'overtime_entries':'Nhiệm vụ ngoài ca và tổng phút do người dùng khai báo; chỉ CONFIRMED mới được tính.',
        'overtime_revisions':'Lịch sử bất biến của mỗi lần sửa/xác nhận/hủy nhiệm vụ.',
        'planning_months':'Tháng, profile hiện hành, giả định và hai con trỏ khác nghĩa: baseline V0/current đã áp dụng.',
        'employee_monthly_settings':'Roster, tên, nhóm, ĐĐPT và công chuẩn theo tháng; là cấu hình nghiệp vụ từng kỳ.',
        'holidays':'Các ngày lễ của tháng, không suy từ lịch quốc gia ngoài dữ liệu khai báo.',
        'staffing_demands':'Số người cần đúng cho mỗi ngày/ca; thắng giá trị mặc định khi tổng hợp input.',
        'historical_assignments':'Neo lịch sử nhập/đã truyền cho tháng. Nguồn biên tháng đã có lịch được resolver ưu tiên; snapshot giữ bản tại lần chạy.',
        'requests':'Nội dung và trạng thái yêu cầu hiện tại; chỉ một yêu cầu hoạt động mỗi người/ngày.',
        'request_revisions':'Lịch sử nội dung/trạng thái yêu cầu và việc áp dụng/hủy.',
        'preferences':'Nguyện vọng mềm hiện hành, trọng số và ca tùy loại nguyện vọng.',
        'input_snapshots':'Đầu vào đã tổng hợp, digest, provenance và work policy bất biến.',
        'schedule_versions':'Phiên bản lịch, parent, snapshot, nguồn, trạng thái và proof; không chứa bản tổng công thứ hai.',
        'schedule_assignments':'Toàn bộ grid của version, một mã/người/ngày; lịch sử không bị update/delete.',
        'schedule_locks':'Ô người/ngày được người quản lý khóa cho các lần sửa tiếp theo.',
        'schedule_changes':'Chênh lệch cells của một version so lịch tham chiếu, phục vụ hậu kiểm.',
        'solver_runs':'Job bền vững: input refs, options, trạng thái, log, cancellation và candidate/result refs.',
        'objective_scores':'Vector theo tầng tại lúc tạo version; bằng chứng tối ưu, không phải thống kê hiện hành.',
        'validation_results':'Báo cáo Independent Validator lưu với phiên bản.',
        'audit_logs':'Sự kiện nghiệp vụ; entity_id là định danh sự kiện, không phải FK tới mọi loại đối tượng.',
        'import_records':'Dấu vết nguồn/import hash và kết quả đối chiếu để import lặp không tạo dữ liệu trùng.',
        'business_schedules':'Trạng thái tháng V1/V2: V1 đang chọn, mốc chốt, operational revision và cờ biên. V0 chỉ dẫn xuất từ PlanningMonth.',
        'operational_assignments':'Grid V2 có thể sửa, ghi cùng swap log và operational revision.',
        'swap_logs':'Giao dịch đổi ca bất biến, thay đổi cells, người khai báo/đồng thuận và báo cáo kiểm tra.',
        'v1_publications':'Tham chiếu bất biến mỗi lần công bố dự kiến V1; không phải mốc chốt.',
        'v1_reopens':'Hồ sơ mở lại V1, V2/swap cutoff cũ và version chốt thay thế sau này.'}
    rows=[]
    for name,table in sorted(m.Base.metadata.tables.items()):
        rows.extend(['### `'+name+'`','',descriptions[name],'', '| Column | Type | Nullable | PK | FK / default |','|---|---|---|---|---|'])
        for column in table.columns:
            refs=', '.join(f.target_fullname for f in column.foreign_keys)
            default=column.default.arg if column.default is not None else None
            if callable(default):default=getattr(default,'__name__','callable')
            details=refs+(' ; default='+str(default) if default is not None else '')
            rows.append('| '+' | '.join(cell(v) for v in [column.name,column.type,column.nullable,column.primary_key,details])+' |')
        rows.append('')
        constraints=sorted(str(c.sqltext) if hasattr(c,'sqltext') else 'UNIQUE('+','.join(c.columns.keys())+')' for c in table.constraints if c.__class__.__name__ in ('CheckConstraint','UniqueConstraint'))
        if constraints:rows.extend(['Constraints: '+ '; '.join('`'+cell(c)+'`' for c in constraints)+'.',''])
        if table.indexes:
            indexes=[]
            for index in sorted(table.indexes,key=lambda i:i.name or ''):
                where=index.dialect_options['sqlite'].get('where')
                indexes.append(('UNIQUE ' if index.unique else '')+str(index.name)+'('+','.join(index.columns.keys())+')'+(' WHERE '+str(where) if where is not None else ''))
            rows.extend(['Indexes: '+', '.join('`'+cell(index)+'`' for index in indexes)+'.',''])
    replace_section(ROOT/'docs/DATABASE.md','<!-- SCHEMA_REFERENCE -->','\n'.join(rows))


def rules():
    def tests(rule):
        if rule.startswith('INPUT'):return 'test_input, test_validator51, test_validator52'
        if rule.startswith('A'):return 'test_staffing, test_continuity, test_effective_inputs, test_validator52'
        if rule.startswith('B'):return 'test_sequences, test_transitions, test_validator53, test_work_time_toggle'
        if rule.startswith('C'):return 'test_credits, test_admin, test_validator52'
        if rule.startswith('D'):return 'test_admin, test_admin_support, test_direct_swap'
        return {'STAGE3':'test_credits, test_admin, test_engine','E01':'test_quality', 'E02':'test_night_balance',
            'E03a':'test_day_balance_v2','E03b':'test_day_balance_v2','E04a':'test_rest_balance','E04b':'test_rest_balance',
            'E05':'test_rotation, test_flexible49','E06':'test_preferences','REPAIR':'test_v50, test_cascade, test_repair_balance'}.get(rule,'test_engine, test_clean_release')
    rows=['| ID / kind | Criterion | Source | Tests (`tests/`) |','|---|---|---|---|']
    for rule in RULES:
        criterion=rule.criterion
        if rule.id=='REPAIR':criterion='Công tắc minimize_schedule_changes của pipeline FRESH cũ không phải chế độ REPAIR web. REPAIR web có R1–R8 và CASCADE riêng, được mô tả ở trên.'
        rows.append('| '+' | '.join(cell(v) for v in [rule.id+' / '+rule.kind.value,criterion,'; '.join(rule.source),tests(rule.id)])+' |')
    replace_section(ROOT/'docs/RULES_AND_OBJECTIVES.md','<!-- RULE_CATALOG -->','\n'.join(rows))


def modules():
    graph=module_graph(ROOT);reverse={name:[] for name in graph['edges']}
    for source,targets in graph['edges'].items():
        for target in targets:reverse.setdefault(target,[]).append(source)
    rows=['# Module inventory','', 'Generated from tracked/untracked source (gitignore respected), including nested and dynamic imports. Read/write ownership is explained in DATABASE and ARCHITECTURE; model names here are direct AST references, not a complete transitive query trace.','', 'Cycles: `'+str(graph['cycles'])+'`.','']
    for module in graph['modules']:
        path=module['path'];name=path[:-3].replace('/','.')
        if name.endswith('.__init__'):name=name[:-9]
        rows.extend(['## `'+path+'`','',cell(module.get('docstring') or 'See public functions and callers below.'),'',
            '- Imports: '+', '.join('`'+x+'`' for x in module['imports'])+'.',
            '- Callers: '+', '.join('`'+x+'`' for x in sorted(reverse.get(name,[])))+'.',
            '- Direct model references: '+', '.join('`'+x+'`' for x in module['models'])+'.'])
        if module['routes']:rows.append('- Routes: '+cell(module['routes'])+'.')
        rows.append('- Functions: '+', '.join('`'+f['name']+':'+str(f['line'])+'`' for f in module['functions'])+'.')
        rows.append('')
    (ROOT/'docs/refactor/MODULE_INVENTORY.md').write_text('\n'.join(rows),encoding='utf-8',newline='\n')


def test_reference(log=None):
    groups={
        'autoshift5/admin_support.py':'test_admin_support, test_admin, test_effective_inputs; e2e_admin_support',
        'autoshift5/business_api.py':'test_business_lifecycle, test_direct_swap, test_v1_publications, test_v1_reopening, test_read_views; e2e_business',
        'autoshift5/overtime_api.py':'test_overtime; e2e_overtime',
        'autoshift5/replan_api.py':'test_replan; e2e_replan',
        'autoshift5/api.py':'test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management'}
    rows=['### API entry points','', 'Mapping below identifies the regression group, not an assertion that every endpoint has a dedicated HTTP happy-path test. Domain/service checks and browser checks are distinguished in the matrix above. CLI and indirect worker entry points are listed in MODULE_INVENTORY.', '', '| Method | Path | Router | Regression group |','|---|---|---|---|']
    for module in module_graph(ROOT)['modules']:
        for method,path in module['routes']:
            rows.append('| '+' | '.join(cell(v) for v in (method,path,module['path'],groups[module['path']]))+' |')
    rows.extend(['','### Backend test execution',''])
    executed=[]
    if log:
        raw=Path(log).read_bytes()
        encoding='utf-16' if raw.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig'
        text=raw.decode(encoding)
        starts=list(re.finditer(r'^test_\w+ \(([^)]+)\)',text,re.MULTILINE))
        for index,match in enumerate(starts):
            block=text[match.end():starts[index+1].start() if index+1<len(starts) else len(text)]
            status=re.search(r'(?:^|\.\.\. )(ok|FAIL|ERROR|skipped[^\n]*)\s*$',block,re.MULTILINE)
            executed.append((match[1],'PASS' if status and status[1]=='ok' else status[1] if status else 'NOT_RUN'))
        if not executed:raise ValueError('No verbose unittest results found in '+str(log))
        count=re.search(r'^Ran (\d+) tests? ',text,re.MULTILINE)
        if count and len(executed)!=int(count[1]):raise ValueError('Parsed test count differs from unittest summary')
        rows.extend(['Evidence: `'+Path(log).name+'`; parsed '+str(len(executed))+' executed tests.',''])
    else:
        for path in sorted((ROOT/'tests').glob('test_*.py')):
            tree=ast.parse(path.read_text(encoding='utf-8-sig'))
            for cls in tree.body:
                if isinstance(cls,ast.ClassDef):
                    for fn in cls.body:
                        if isinstance(fn,ast.FunctionDef) and fn.name.startswith('test_'):
                            executed.append((path.stem+'.'+cls.name+'.'+fn.name,'NOT_RUN'))
        rows.extend(['No execution log supplied: the rows below are an inventory only.',''])
    rows.extend(['| Test ID | Source | Result |','|---|---|---|'])
    for name,status in executed:
        module=name.split('.')[0]
        rows.append('| `'+name+'` | [`'+module+'.py`](../../tests/'+module+'.py) | '+status+' |')
    replace_section(ROOT/'docs/refactor/TEST_MATRIX.md','<!-- TEST_REFERENCE -->','\n'.join(rows))


def change_reference():
    changes=subprocess.check_output(['git','diff','--name-status','--find-renames','fe83cce'],cwd=ROOT,text=True)
    rows=['| Git status | File |','|---|---|']
    for line in changes.splitlines():
        status,*paths=line.split('\t')
        rows.append('| '+status+' | '+cell(' → '.join(paths))+' |')
    replace_section(ROOT/'docs/refactor/FINAL_REPORT.md','<!-- CHANGED_FILES -->','\n'.join(rows))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--test-log',type=Path)
    args=parser.parse_args()
    schema();rules();modules();test_reference(args.test_log);change_reference()
    print('Regenerated schema, rule, module and test appendices.')
