import java.io.*;
import java.util.*;

public class Main {
    static int shortestTime(String tasks, int n) {
        //@ start
        int[] count = new int[26];
        for (char c : tasks.toCharArray()) count[c - 'A']++;
        PriorityQueue<Integer> heap = new PriorityQueue<>(Comparator.reverseOrder());
        for (int c : count) {
            if (c > 0) heap.add(c);
        }
        int time = 0;
        while (!heap.isEmpty()) {
            //@ round
            List<Integer> again = new ArrayList<>();
            int ran = 0;
            while (ran <= n && !heap.isEmpty()) {
                int left = heap.poll() - 1;
                if (left > 0) again.add(left);
                ran++;
            }
            //@ back
            heap.addAll(again);
            //@ time
            time += heap.isEmpty() ? ran : n + 1;
        //@ -
        }
        //@ done
        return time;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String tasks = in.readLine().trim();
        int n = Integer.parseInt(in.readLine().trim());
        System.out.println(shortestTime(tasks, n));
    //@ -
    }
}
