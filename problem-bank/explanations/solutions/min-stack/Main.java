import java.io.*;
import java.util.*;

public class Main {
    static List<Integer> run(String[] ops, int[] xs) {
        //@ start
        Deque<int[]> stack = new ArrayDeque<>();  // value, smallest so far
        List<Integer> out = new ArrayList<>();
        for (int i = 0; i < ops.length; i++) {
            //@ push
            if (ops[i].equals("push")) {
                int x = xs[i];
                int smallest = stack.isEmpty() ? x : Math.min(x, stack.peek()[1]);
                stack.push(new int[]{x, smallest});
            //@ pop
            } else if (ops[i].equals("pop")) {
                stack.pop();
            //@ top
            } else if (ops[i].equals("top")) {
                out.add(stack.peek()[0]);
            //@ min
            } else {
                out.add(stack.peek()[1]);
            }
        //@ -
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        String[] ops = new String[n];
        int[] xs = new int[n];
        for (int i = 0; i < n; i++) {
            String[] parts = in.readLine().trim().split(" ");
            ops[i] = parts[0];
            if (parts.length > 1) xs[i] = Integer.parseInt(parts[1]);
        }
        StringBuilder out = new StringBuilder();
        for (int x : run(ops, xs)) out.append(x).append("\n");
        System.out.print(out);
    //@ -
    }
}
