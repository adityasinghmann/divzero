#include <iostream>
using namespace std;

struct Node {
    int val;
    Node* next = nullptr;
};

Node* reverseBetween(Node* head, int left, int right) {
    //@ start
    Node dummy{0, head};
    Node* before = &dummy;
    //@ walk
    for (int i = 1; i < left; i++) before = before->next;
    Node* tail = before->next;
    for (int i = left; i < right; i++) {
        //@ move
        Node* moved = tail->next;
        tail->next = moved->next;
        moved->next = before->next;
        before->next = moved;
    //@ -
    }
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
    Node* head = readList();
    int left, right;
    cin >> left >> right;
    printList(reverseBetween(head, left, right));
//@ -
}
