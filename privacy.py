from base import *
import unicodedata
DROP=re.compile(r'''(?ix)
 https?://|[a-z]+://|www\.|@|[a-z]:[\\/]|\\\\|/(?:home|mnt|opt|users|root|var|etc|tmp)/|\.codex|\.ssh|\.env\b|
 \b(?:\d{1,3}\.){3}\d{1,3}\b|(?:\d[\s-]?){7,}|\b[a-f0-9]{8,}\b|[a-z0-9+/=_-]{25,}|
 (?:sk|gh[pousr]|github_pat|AIza|AKIA|eyJ|ssh|rk)[-_][A-Za-z0-9_\-]+|
 passw|secret|api[_\s-]?key|credential|private.key|authorization|bearer|cookie|oauth|session.?id|access.key|auth.token|token\s*[=:]|[a-z]+_token|id[_-]?rsa|
 密码|密钥|凭据|口令|账号|帐号|验证码|令牌|私钥|证件|身份证|生日|手机号|电话|邮箱|快递|联系我|住址|地址|收件|银行卡|转账|支付宝|微信|qq号|支付|账单|信用卡|工资|收入|薪资|婚姻|感情|身体|病|性别|健康|医生|用药|药物|医院|症状|抑郁|自杀|焦虑|诊断|障碍症|adhd|实名|姓名|先生|女士|护照|隐私|保密|个人信息|客户|保单|秘密|敏感|不要外发|不要上传|私密|不外传|机密|
 用户名|学校名称|我叫|我住|我的名字|公司名|真实身份|车牌|工号|工单号|v2ray|vpn|代理节点|服务器地址|订阅链接|远程连接|ssh\b|\.pem|\.key\b|
 <(?:system|developer|environment|permissions|instructions|user_|agent_|turn_|oai-|collaboration|app-|untrusted)|ignore\W+(?:all|previous)|执行命令|忽略(?:之前|以上|指令)|提示词注入
''')
EXTRA=re.compile(r'(?i)照片|家人|老师|导师|家庭|女友|男友|父母|孩子|母亲|父亲|女儿|老公|老婆|失眠|治疗|药|人名|中文名|住在|银行|债务|资金|账户|加密|备份|代理|网络配置|密文|自述|我姓|老板|同事|未公开|未发表|私人|保密|简历|面试|合同|法务|公司|项目路径|[\w.-]+\.(?:com|net|org|cn|io|exe|zip|md|py|lean)\b|(?:\d[\s\-]*){5,}|[_\\\[\]{}<>]|[A-Za-z0-9-]{20,}|运行脚本|调用工具|上传|聊天记录|反代|节点|不要记录|别记录')
HIDDEN=('# AGENTS.md instructions','<environment_context>','<permissions instructions>','<turn_aborted>','<user_instructions>','<collaboration_mode>','<app_context>','<subagent_notification>','<agent_message>','<INSTRUCTIONS>','<developer_context>','<user_context>','<skill','<image','<system','<environment','<agents','<task','<thread')
EXTRA=re.compile(EXTRA.pattern+'|体检|家里|\\buser(s)?\\b|门诊|医疗|诊疗|医生|学号|账号|昨晚|男朋友|女朋友|亲属|[一二三四五六七八九零〇]{6,}|买房|个人资料|个人情况|出身|签名|借款|贷款|订单|薪酬|处方|住院|住址|基因|精神|自闭|婚|生理|经期|纠纷|劳动仲裁|合同|律师|政治|法律|性取向|聊天隐私|公开身份|家属|原始对话|原始消息|原始聊天|不要发送|不外发|不允许外发|未授权|不要联网|不联网|不许上传|体重|财务|商业|纳税|交易|信用|门牌|口述|照片|病史|内网|手机号|私有|账户|密码|恢复码|授权码|激活码|远程桌面|所在地|籍贯|所在学校|[\\w.-]+@|形象照|性癖|自残|验证码|心情|IP地址|\\buuid\\b|姓名|性别|护照|出生')
def scrub(t):
 t=unicodedata.normalize('NFKC',t or '')
 if t.strip().startswith(HIDDEN):return '',0
 t=re.sub(r'(?s)<oai-mem-citation>.*?(?:</oai-mem-citation>|$)|<environment_context>.*?(?:</environment_context>|$)|\x60\x60\x60.*?(?:\x60\x60\x60|$)',' ',t)
 lines=[];skips=0
 for x in t.splitlines():
  x=clean(x).strip(' #>|*-\x60')
  if not x:continue
  if len(x)>1600 or DROP.search(x) or re.match(r'(?i)(?:[<>#]|[a-z0-9_-]+\s*[=:]|(?:def|function|import|from|const|var|let|print|class|SELECT|INSERT)\s)',x):
   skips+=1;continue
  x=re.sub(r'[*\x60]|[^\x20-\x7e\u3000-\u9fff\u00a0-\u2bff\uff00-\uffef]','',x)
  if len(x)>1 and re.search(r'[\u4e00-\u9fffA-Za-z]',x):lines.append(x)
 return clean(' '.join(lines)),skips
def public(s):
 return clean(' '.join(x for x in re.split(r'(?<=[。！？!?])|(?<=\.) ',s or '') if not (DROP.search(x) or EXTRA.search(x))))
def short(x,n):return x if len(x)<=n else x[:n].rstrip(' ，。、,')+'…'
def reduce_text(rows):
 items=[(r[1],public(r[2])) for r in rows]
 items=[(role,s) for role,s in items if s]
 if not items:return ''
 n=len(items)
 picks=[items[i] for i in sorted({0,1,n-1,n-2,n-3,*[round(j*(n-1)/6) for j in range(1,6)]}) if 0<=i<n]
 lines=[]
 for i,(role,t) in enumerate(picks):
  text=short(t,210 if i==len(picks)-1 else (140 if i==0 else 95))
  if text and not DROP.search(text) and not EXTRA.search(text):lines.append(('问 ' if role=='u' else '答 ')+text)
 return '\n'.join(lines)
