import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static List<Integer> findOrder(int n, int[][] rules) {
        //@ graph
        List<List<Integer>> opens = new ArrayList<>();
        for (int i = 0; i < n; i++) opens.add(new ArrayList<>());
        int[] missing = new int[n];
        for (int[] rule : rules) {
            opens.get(rule[1]).add(rule[0]);
            missing[rule[0]]++;
        }
        //@ ready
        PriorityQueue<Integer> ready = new PriorityQueue<>();
        for (int course = 0; course < n; course++) {
            if (missing[course] == 0) ready.add(course);
        }
        List<Integer> order = new ArrayList<>();
        //@ take
        while (!ready.isEmpty()) {
            int course = ready.remove();
            order.add(course);
            //@ open
            for (int later : opens.get(course)) {
                missing[later]--;
                if (missing[later] == 0) ready.add(later);
            }
        //@ -
        }
        //@ done
        return order.size() == n ? order : List.of();
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int n = next(), m = next();
        int[][] rules = new int[m][2];
        for (int i = 0; i < m; i++) {
            rules[i][0] = next();
            rules[i][1] = next();
        }
        List<Integer> order = findOrder(n, rules);
        StringBuilder out = new StringBuilder(order.isEmpty() ? "EMPTY" : "");
        for (int course : order) out.append(course).append(" ");
        System.out.println(out);
    //@ -
    }
}
