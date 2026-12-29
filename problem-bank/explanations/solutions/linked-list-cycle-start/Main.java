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

    static Node cycleStart(Node head) {
        //@ start
        Node slow = head, fast = head;
        while (fast != null && fast.next != null) {
            //@ run
            slow = slow.next;
            fast = fast.next.next;
            //@ meet
            if (slow == fast) {
                Node finder = head;
                while (finder != slow) {
                    //@ walk
                    finder = finder.next;
                    slow = slow.next;
                //@ -
                }
                //@ found
                return finder;
            }
        //@ -
        }
        //@ none
        return null;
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

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        Node head = readList(in);
        int pos = Integer.parseInt(in.readLine().trim());
        if (pos >= 0) {
            Node target = head, last = head;
            for (int i = 0; i < pos; i++) target = target.next;
            while (last.next != null) last = last.next;
            last.next = target;
        }
        Node start = cycleStart(head);
        System.out.println(start == null ? "NONE" : start.val);
    //@ -
    }
}
