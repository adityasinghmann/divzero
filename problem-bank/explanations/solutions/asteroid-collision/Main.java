import java.io.*;
import java.util.*;

public class Main {
    static List<Integer> collide(int[] asteroids) {
        //@ start
        List<Integer> stack = new ArrayList<>();
        for (int x : asteroids) {
            boolean alive = true;
            while (alive && x < 0 && !stack.isEmpty()
                    && stack.get(stack.size() - 1) > 0) {
                //@ crash
                int top = stack.get(stack.size() - 1);
                alive = top < -x;
                if (top <= -x) stack.remove(stack.size() - 1);
            //@ -
            }
            //@ push
            if (alive) stack.add(x);
        //@ -
        }
        //@ done
        return stack;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] asteroids = new int[n];
        for (int i = 0; i < n; i++) asteroids[i] = Integer.parseInt(tokens.nextToken());
        List<Integer> left = collide(asteroids);
        StringBuilder out = new StringBuilder(left.isEmpty() ? "EMPTY" : "");
        for (int x : left) out.append(x).append(" ");
        System.out.println(out);
    //@ -
    }
}
