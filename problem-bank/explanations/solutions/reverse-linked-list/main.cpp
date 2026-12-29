#include <iostream>
using namespace std;

struct Node {
    int val;
    Node* next = nullptr;
};

Node* reverse(Node* head) {
    //@ start
    Node *prev = nullptr, *cur = head;
    while (cur) {
        //@ save
        Node* after = cur->next;
        //@ turn
        cur->next = prev;
        //@ step
        prev = cur;
        cur = after;
    //@ -
    }
    //@ done
    return prev;
//@ -
}

//@ io
Node* readList() {
    int n;
    cin >> n;
    Node start{0}, *tail = &start;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        tail = tail->next = new Node{x};
    }
    return start.next;
}
//@ -

//@ io
void printList(Node* node) {
    for (; node; node = node->next) cout << node->val << " ";
    cout << "\n";
}
//@ -

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    printList(reverse(readList()));
//@ -
}
