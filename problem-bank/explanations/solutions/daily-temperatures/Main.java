import java.io.*;
import java.util.*;

public class Main {
    static int[] waitingDays(int[] temperatures) {
        //@ start
        int n = temperatures.length;
        int[] wait = new int[n];
        Deque<Integer> stack = new ArrayDeque<>();
        for (int i = 0; i < n; i++) {
            while (!stack.isEmpty() && temperatures[stack.peek()] < temperatures[i]) {
                //@ warmer
                int day = stack.pop();
                wait[day] = i - day;
            //@ -
            }
            //@ push
            stack.push(i);
        //@ -
        }
        //@ done
        return wait;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] temperatures = new int[n];
        for (int i = 0; i < n; i++) {
            temperatures[i] = Integer.parseInt(tokens.nextToken());
        }
        StringBuilder out = new StringBuilder();
        for (int x : waitingDays(temperatures)) out.append(x).append(" ");
        System.out.println(out);
    //@ -
    }
}
