Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class WindowTools {
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
}
'@
$p = Get-Process msedge | Where-Object { $_.MainWindowTitle -like 'Bachata Musicality Studio*' } | Select-Object -First 1
if ($p) { [WindowTools]::ShowWindow($p.MainWindowHandle, 9); [WindowTools]::SetForegroundWindow($p.MainWindowHandle) }
