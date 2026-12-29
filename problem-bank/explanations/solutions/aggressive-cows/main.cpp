#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int cowsThatFit(const vector<int>& stalls, int gap) {
    //@ place
    int placed = 1, last = stalls[0];
    for (int stall : stalls) {
        if (stall - last >= gap) {
            placed++;
            last = stall;
        }
    }
    return placed;
//@ -
}

int widestGap(vector<int>& stalls, int c) {
    //@ start
    sort(stalls.begin(), stalls.end());
    int lo = 1, hi = stalls.back() - stalls[0];
    while (lo < hi) {
        //@ middle
        int mid = lo + (hi - lo + 1) / 2;
        int placed = cowsThatFit(stalls, mid);
        //@ cut
        if (placed >= c) lo = mid;
        else hi = mid - 1;
    //@ -
    }
    //@ done
    return lo;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> stalls(n);
    for (int& x : stalls) cin >> x;
    int c;
    cin >> c;
    cout << widestGap(stalls, c) << "\n";
//@ -
}
