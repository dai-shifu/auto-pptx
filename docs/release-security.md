# 发布安全

正式发布：回归测试 → Windows 构建与启动检查 → SHA256 与 EXE 构建证明 → 验证构建证明及哈希 → Release 草稿 → 人工验收发布。

公开附件仅 EXE 与 SHA256SUMS.txt。手动 Run workflow 仅生成试验包，不创建 Release。暂不引入 ClamAV、自动恶意软件扫描、SBOM 或独立安全报告。构建证明不等于病毒检测或 Authenticode 签名，也不保证 Chrome 不拦截。

正式发布前按 docs/开发.md 执行真实 Windows PPT 生成验收，核查实际 SHA256，并人工检查软件安全。可验证构建来源：

```bash
gh attestation verify auto-pptx-vX.Y.Z-windows-x64.exe --repo dai-shifu/auto-pptx --source-ref refs/tags/vX.Y.Z --signer-workflow dai-shifu/auto-pptx/.github/workflows/release.yml --deny-self-hosted-runners
```

出现安全告警时核查哈希和实际检测结果；真实风险暂停分发，误报走官方复核渠道。历史 v1.1.0 不补造证据、不覆盖发布文件。
