#include <iostream>
using namespace std;

struct Node {
    int val;
    Node* next = nullptr;
};

Node* merge(Node* a, Node* b) {
    //@ start
    Node dummy{0};
    Node* tail = &dummy;
    while (a && b) {
        //@ take
        if (a->val <= b->val) {
            tail->next = a;
            a = a->next;
        } else {
            tail->next = b;
            b = b->next;
        }
        tail = tail->next;
    //@ -
    }
    //@ rest
    tail->next = a ? a : b;
    //@ done
    return dummy.next;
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
    Node *a = readList(), *b = readList();
    printList(merge(a, b));
//@ -
}
