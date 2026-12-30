#pragma once
#include <array>
#include <vector>
namespace face{
using Length=std::array<int,11>;
using Shape=std::vector<Length>;
constexpr int ax[11][2]={{-1,0},{-1,1},{0,1},{-1,1},{-1,0},{0,-1},{1,-1},{0,-1},{1,-1},{1,0},{0,1}};
}
