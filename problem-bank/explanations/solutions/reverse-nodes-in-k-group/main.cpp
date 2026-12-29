#include <iostream>
using namespace std;

struct Node {
    int val;
    Node* next = nullptr;
};

Node* reverseGroups(Node* head, int k) {
    //@ start
    Node dummy{0, head};
    Node* before = &dummy;
    while (true) {
        //@ count
        Node* last = before;
        for (int i = 0; i < k; i++) {
            last = last->next;
            if (!last) return dummy.next;
        }
        //@ first
        Node* tail = before->next;
        while (before->next != last) {
            //@ move
            Node* moved = tail->next;
            tail->next = moved->next;
            moved->next = before->next;
            before->next = moved;
        //@ -
        }
        //@ next
        before = tail;
    //@ -
    }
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
    int k;
    cin >> k;
    printList(reverseGroups(head, k));
//@ -
}
