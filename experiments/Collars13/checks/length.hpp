#pragma once
#include <array>
#include <vector>
namespace face{
using Length=std::array<int,13>;
using Shape=std::vector<Length>;
constexpr int ax[13][2]={{1,-1},{1,0},{1,-1},{1,0},{0,1},{-1,0},{-1,1},{0,1},{-1,1},{-1,0},{0,-1},{-1,0},{0,-1}};
}
