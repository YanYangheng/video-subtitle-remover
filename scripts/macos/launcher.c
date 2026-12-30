#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(void) {
    int log = open(VSR_ROOT "/logs/gui-launch.log", O_WRONLY | O_CREAT | O_APPEND, 0600);
    if (log < 0) {
        perror("Open VSR log");
        return 1;
    }
    dup2(log, STDOUT_FILENO);
    dup2(log, STDERR_FILENO);
    close(log);

    setenv("PATH", "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin", 1);
    setenv("TMPDIR", VSR_ROOT "/tmp", 1);
    setenv("XDG_CACHE_HOME", VSR_ROOT "/cache", 1);
    setenv("MPLCONFIGDIR", VSR_ROOT "/cache/matplotlib", 1);
    setenv("PYTORCH_ENABLE_MPS_FALLBACK", "1", 1);

    if (chdir(VSR_ROOT) != 0) {
        perror("Open VSR source");
        return 1;
    }
    execl(VSR_PYTHON, VSR_PYTHON, "-X", "faulthandler", "-u", "gui.py", (char *)NULL);
    perror("Start VSR Python");
    return 1;
}
