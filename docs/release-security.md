# 发布安全

正式发布：回归测试 → Windows 构建与启动检查 → SHA256、锁定依赖 SBOM、EXE 构建证明 → Linux ClamAV 扫描 → 验证 EXE 构建证明 → Release 草稿 → 人工验收发布。公开附件仅 EXE 和 SHA256SUMS.txt；SBOM、扫描报告和编译报告保留在 Actions Artifacts（30 天）。SBOM 不是完整原生组件清单。

手动 Run workflow 也会扫描试验包，不创建 Release。检测异常或扫描器故障都阻止自动发布；核查日志后独立重跑 security，无需重新编译。草稿重跑复用安全产物。扫描无检出不保证安全，构建证明不等于 Authenticode 签名，也不保证 Chrome 不拦截。

正式发布前仍按 docs/开发.md 执行真实 Windows PPT 生成验收，并核查实际 SHA256。验证构建来源：

```bash
gh attestation verify auto-pptx-vX.Y.Z-windows-x64.exe --repo dai-shifu/auto-pptx --source-ref refs/tags/vX.Y.Z --signer-workflow dai-shifu/auto-pptx/.github/workflows/release.yml --deny-self-hosted-runners
```

出现安全告警时核查哈希和检测结果；真实风险暂停分发，误报走官方复核渠道。历史 v1.1.0 不补造证据、不覆盖发布文件。
