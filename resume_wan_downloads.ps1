$items = @(
  @{ Url = 'https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/diffusion_models/wan2.1_t2v_1.3B_fp16.safetensors'; Dest = 'D:\comfyui\ComfyUI_windows_portable_nvidia\ComfyUI_windows_portable\ComfyUI\models\diffusion_models\wan2.1_t2v_1.3B_fp16.safetensors' },
  @{ Url = 'https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors'; Dest = 'D:\comfyui\ComfyUI_windows_portable_nvidia\ComfyUI_windows_portable\ComfyUI\models\text_encoders\umt5_xxl_fp8_e4m3fn_scaled.safetensors' }
)
foreach ($item in $items) {
  & curl.exe -L --retry 20 --retry-all-errors -C - -o $item.Dest $item.Url
  if ($LASTEXITCODE -ne 0) { throw "curl failed for $($item.Dest)" }
}
Get-Item -LiteralPath $items.Dest | Select-Object Name,@{Name='SizeGB';Expression={[math]::Round($_.Length/1GB,2)}} | Format-Table -AutoSize
