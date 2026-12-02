# 发布安全

正式发布：回归测试 → Windows 构建与启动检查 → SHA256 与 EXE 构建证明 → Linux ClamAV 扫描 → 验证 EXE 构建证明、核对扫描哈希 → Release 草稿 → 人工验收发布。

安全扫描结果记录在 Actions 日志；security 仅在扫描成功后输出 EXE SHA256，draft 复用原始构建 artifact 并匹配该哈希。无需 SBOM、独立扫描报告或重复上传 artifact。公开附件仅 EXE 与 SHA256SUMS.txt。

手动 Run workflow 同样扫描试验包，不创建 Release。检测异常或扫描器故障均阻止自动发布；核查日志后独立重跑 security，无需重新编译。扫描无检出不保证安全，构建证明不等于 Authenticode 签名，也不保证 Chrome 不拦截。

正式发布前按 docs/开发.md 执行真实 Windows PPT 生成验收，核查实际 SHA256。可验证构建来源：

```bash
gh attestation verify auto-pptx-vX.Y.Z-windows-x64.exe --repo dai-shifu/auto-pptx --source-ref refs/tags/vX.Y.Z --signer-workflow dai-shifu/auto-pptx/.github/workflows/release.yml --deny-self-hosted-runners
```

出现安全告警时核查哈希和检测结果；真实风险暂停分发，误报走官方复核渠道。历史 v1.1.0 不补造证据、不覆盖发布文件。
