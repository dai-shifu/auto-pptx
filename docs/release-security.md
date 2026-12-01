# 发布安全与可信度

正式 Tag 构建先通过回归测试、真实 Windows EXE 启动与配置检查，再生成锁定 Python 依赖的 CycloneDX SBOM（不是完整原生组件清单）和 GitHub 构建证明。独立 security 任务验证构建证明、更新 ClamAV 签名库、扫描准确的 EXE 并证明扫描报告；draft 任务复用已校验的安全产物、验证全部证明，再上传 EXE、SHA256SUMS.txt、sbom.cdx.json、release-security.json。仅重跑 draft 可复用原安全证据；重新扫描得到不同证据而已有同名附件时须显式处理冲突，不覆盖。任何扫描或证明失败均停止上传，不自动绕过。无检出不是无病毒保证，构建证明不等于 Windows Authenticode 签名。

验收仍须使用同一个正式 EXE 按 docs/开发.md 执行真实 PPT 生成、SHA256 检查、Windows Defender 更新后扫描及独立 Chrome 环境下载验证。记录实际结果和时间，不声称未执行的检查成功。使用 GitHub CLI 验证：

```bash
gh attestation verify auto-pptx-vX.Y.Z-windows-x64.exe --repo dai-shifu/auto-pptx --source-ref refs/tags/vX.Y.Z --signer-workflow dai-shifu/auto-pptx/.github/workflows/release.yml --deny-self-hosted-runners
```

若有恶意软件报告，先停止发布；已发布版本须联系镜像维护者暂停同步和分发、确认哈希、审计依赖与构建环境。不要通过换扩展名、关闭浏览器安全或签名绕过检测。经核实为误报，可通过 Google Search Console 安全问题复核或 Microsoft https://www.microsoft.com/en-us/wdsi/filesubmission 申诉。对公开 EXE 先按 SHA256 查询多引擎结果，不自动上传给外部服务。历史 v1.1.0 无上述新证据，不改写其附件；若需修复则发布新版本。
