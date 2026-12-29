#include <algorithm>
#include <climits>
#include <iomanip>
#include <iostream>
#include <vector>
using namespace std;

double median(vector<int>& a, vector<int>& b) {
    //@ start
    if (a.size() > b.size()) swap(a, b);
    int n = a.size(), m = b.size();
    int half = (n + m + 1) / 2;
    int lo = 0, hi = n;
    while (true) {
        //@ cut
        int i = (lo + hi) / 2;
        int j = half - i;
        //@ borders
        int aLeft = i > 0 ? a[i - 1] : INT_MIN, aRight = i < n ? a[i] : INT_MAX;
        int bLeft = j > 0 ? b[j - 1] : INT_MIN, bRight = j < m ? b[j] : INT_MAX;
        //@ move
        if (aLeft > bRight) {
            hi = i - 1;
        } else if (bLeft > aRight) {
            lo = i + 1;
        } else {
            //@ done
            int low = max(aLeft, bLeft);
            if ((n + m) % 2 == 1) return low;
            return (low + min(aRight, bRight)) / 2.0;
        }
    //@ -
    }
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    cin >> m;
    vector<int> b(m);
    for (int& x : b) cin >> x;
    cout << fixed << setprecision(1) << median(a, b) << "\n";
//@ -
}
