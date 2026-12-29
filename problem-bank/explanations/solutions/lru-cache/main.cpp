#include <array>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

struct Entry {
    int value, older, newer;  // older and newer are keys
};
const int OLD = -1, NEW = -2;  // the two ends of the list

void unlink(unordered_map<int, Entry>& cache, int key) {
    //@ unlink
    int older = cache[key].older, newer = cache[key].newer;
    cache[older].newer = newer;
    cache[newer].older = older;
//@ -
}

void append(unordered_map<int, Entry>& cache, int key, int value) {
    //@ append
    int last = cache[NEW].older;
    cache[key] = {value, last, NEW};
    cache[last].newer = key;
    cache[NEW].older = key;
//@ -
}

vector<int> run(size_t capacity, const vector<array<int, 3>>& ops) {
    //@ start
    unordered_map<int, Entry> cache;
    cache[OLD] = {0, OLD, NEW};
    cache[NEW] = {0, OLD, NEW};
    vector<int> out;
    for (auto [isGet, key, value] : ops) {
        bool known = cache.count(key);
        if (isGet) {
            //@ get
            if (known) {
                value = cache[key].value;
                unlink(cache, key);
                append(cache, key, value);
                out.push_back(value);
            //@ absent
            } else {
                out.push_back(-1);
            }
        //@ -
        } else {
            //@ put
            if (known) unlink(cache, key);
            append(cache, key, value);
            //@ evict
            if (cache.size() > capacity + 2) {
                int oldest = cache[OLD].newer;
                unlink(cache, oldest);
                cache.erase(oldest);
            }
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
    for (auto& [isGet, key, value] : ops) {
        string op;
        cin >> op >> key;
        isGet = op == "get";
        if (!isGet) cin >> value;
    }
    for (int answer : run(capacity, ops)) cout << answer << "\n";
//@ -
}
