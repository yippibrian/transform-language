set -eu
c++ -O3 -std=c++17 -Wall -Wextra -Werror -shared -fPIC kernel.cpp -o kernel.so
