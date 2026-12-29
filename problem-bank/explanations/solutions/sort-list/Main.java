import java.io.*;
import java.util.*;

public class Main {
    static class Node {
        int val;
        Node next;

        Node(int val) {
            this.val = val;
        }
    }

    static Node merge(Node a, Node b) {
        //@ empty
        Node dummy = new Node(0);
        Node tail = dummy;
        while (a != null && b != null) {
            //@ take
            if (a.val <= b.val) {
                tail.next = a;
                a = a.next;
            } else {
                tail.next = b;
                b = b.next;
            }
            tail = tail.next;
        //@ -
        }
        //@ rest
        tail.next = a != null ? a : b;
        return dummy.next;
    //@ -
    }

    static Node sortList(Node head) {
        //@ small
        if (head.next == null) return head;
        //@ split
        Node slow = head, fast = head.next;
        while (fast != null && fast.next != null) {
            slow = slow.next;
            fast = fast.next.next;
        }
        //@ cut
        Node second = slow.next;
        slow.next = null;
        //@ halves
        Node a = sortList(head);
        Node b = sortList(second);
        //@ join
        return merge(a, b);
    //@ -
    }

    //@ io
    static Node readList(BufferedReader in) throws IOException {
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        Node start = new Node(0), tail = start;
        for (int i = 0; i < n; i++) {
            tail.next = new Node(Integer.parseInt(tokens.nextToken()));
            tail = tail.next;
        }
        return start.next;
    }
    //@ -

    //@ io
    static void printList(Node node) {
        StringBuilder out = new StringBuilder();
        for (; node != null; node = node.next) out.append(node.val).append(" ");
        System.out.println(out);
    }
    //@ -

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        printList(sortList(readList(in)));
    //@ -
    }
}
