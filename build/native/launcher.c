#ifdef _WIN32
#include <windows.h>
#include <wchar.h>
int WINAPI wWinMain(HINSTANCE a,HINSTANCE b,PWSTR c,int d) {
 wchar_t base[32768], py[32768], args[65536];
 if(!GetModuleFileNameW(NULL,base,32768)) return 1;
 wchar_t *slash=wcsrchr(base,L'\\'); if(!slash)return 1;*slash=0;
 swprintf(py,32768,L"%ls\\python\\pythonw.exe",base);
 swprintf(args,65536,L"\"%ls\" \"%ls\\app\\desktop_launcher.py\"",py,base);
 STARTUPINFOW si={0};si.cb=sizeof(si);PROCESS_INFORMATION pi={0};
 if(!CreateProcessW(py,args,NULL,NULL,FALSE,CREATE_NO_WINDOW,NULL,base,&si,&pi)){
  MessageBoxW(NULL,L"No se pudo iniciar PortCraft. Extrae el ZIP completo antes de abrir la app.",L"PortCraft",MB_OK|MB_ICONERROR);return 1;
 }
 CloseHandle(pi.hThread);CloseHandle(pi.hProcess);return 0;
}
#else
#include <stdint.h>
#include <unistd.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <mach-o/dyld.h>
int main(void){
 char raw[4096],base[4096],py[8192],script[8192];uint32_t size=sizeof(raw);
 if(_NSGetExecutablePath(raw,&size)||!realpath(raw,base))return 1;
 char *s=strrchr(base,'/');if(!s)return 1;*s=0;
 snprintf(py,sizeof(py),"%s/../Resources/python/bin/python3.12",base);
 snprintf(script,sizeof(script),"%s/../Resources/app/desktop_launcher.py",base);
 execl(py,py,script,(char*)0);perror("PortCraft");return 1;
}
#endif
