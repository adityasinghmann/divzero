#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

long long trap(const vector<int>& height) {
    //@ init
    int left = 0, right = (int)height.size() - 1;
    int leftMax = 0, rightMax = 0;
    long long water = 0;
    //@ loop
    while (left < right) {
        //@ left-side
        if (height[left] < height[right]) {
            leftMax = max(leftMax, height[left]);
            water += leftMax - height[left];
            left++;
        //@ right-side
        } else {
            rightMax = max(rightMax, height[right]);
            water += rightMax - height[right];
            right--;
        }
    //@ -
    }
    //@ done
    return water;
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
    cout << trap(height) << "\n";
//@ -
}
