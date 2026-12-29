#include <array>
#include <iostream>
#include <iterator>
#include <list>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

struct Cache {
    unordered_map<int, int> value, uses;  // by key
    unordered_map<int, list<int>> group;  // number of uses -> keys, the oldest first
    unordered_map<int, list<int>::iterator> place;
    int least = 0;
};

void touch(Cache& c, int key) {
    //@ touch
    int count = c.uses[key]++;
    c.group[count].erase(c.place[key]);
    if (c.group[count].empty() && c.least == count) c.least++;
    c.group[count + 1].push_back(key);
    c.place[key] = prev(c.group[count + 1].end());
//@ -
}

vector<int> run(size_t capacity, const vector<array<int, 3>>& ops) {
    //@ start
    Cache c;
    vector<int> out;
    for (auto [isGet, key, x] : ops) {
        bool known = c.value.count(key);
        //@ absent
        if (isGet && !known) {
            out.push_back(-1);
        //@ get
        } else if (isGet) {
            out.push_back(c.value[key]);
            touch(c, key);
        //@ change
        } else if (known) {
            c.value[key] = x;
            touch(c, key);
        //@ -
        } else {
            //@ evict
            if (c.value.size() == capacity) {
                int oldest = c.group[c.least].front();
                c.group[c.least].pop_front();
                c.value.erase(oldest);
                c.uses.erase(oldest);
            }
            //@ insert
            c.value[key] = x;
            c.uses[key] = c.least = 1;
            c.group[1].push_back(key);
            c.place[key] = prev(c.group[1].end());
        //@ -
        }
    }
    //@ done
    return out;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int capacity, n;
    cin >> capacity >> n;
    vector<array<int, 3>> ops(n);
    for (auto& [isGet, key, x] : ops) {
        string op;
        cin >> op >> key;
        isGet = op == "get";
        if (!isGet) cin >> x;
    }
    for (int answer : run(capacity, ops)) cout << answer << "\n";
//@ -
}
