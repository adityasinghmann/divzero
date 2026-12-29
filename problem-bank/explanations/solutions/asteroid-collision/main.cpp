#include <iostream>
#include <vector>
using namespace std;

vector<int> collide(const vector<int>& asteroids) {
    //@ start
    vector<int> stack;
    for (int x : asteroids) {
        bool alive = true;
        while (alive && x < 0 && !stack.empty() && stack.back() > 0) {
            //@ crash
            int top = stack.back();
            alive = top < -x;
            if (top <= -x) stack.pop_back();
        //@ -
        }
        //@ push
        if (alive) stack.push_back(x);
    //@ -
    }
    //@ done
    return stack;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> asteroids(n);
    for (int& x : asteroids) cin >> x;
    vector<int> left = collide(asteroids);
    if (left.empty()) cout << "EMPTY";
    for (int x : left) cout << x << " ";
    cout << "\n";
//@ -
}
