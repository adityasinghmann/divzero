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
        //@ start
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
        //@ done
        return dummy.next;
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
        Node a = readList(in), b = readList(in);
        printList(merge(a, b));
    //@ -
    }
}
