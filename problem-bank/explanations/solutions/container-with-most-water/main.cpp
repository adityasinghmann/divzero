#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int maxArea(const vector<int>& height) {
    //@ init
    int left = 0, right = (int)height.size() - 1;
    int best = 0;
    //@ loop
    while (left < right) {
        //@ area
        int area = (right - left) * min(height[left], height[right]);
        best = max(best, area);
        //@ move-left
        if (height[left] < height[right]) {
            left++;
        //@ move-right
        } else {
            right--;
        }
    //@ -
    }
    //@ done
    return best;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> height(n);
    for (int& h : height) cin >> h;
    cout << maxArea(height) << "\n";
//@ -
}
