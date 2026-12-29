import java.io.*;
import java.util.*;

public class Main {
    static int evaluate(String[] tokens) {
        //@ start
        Deque<Integer> stack = new ArrayDeque<>();
        for (String token : tokens) {
            //@ number
            if (token.length() > 1 || Character.isDigit(token.charAt(0))) {
                stack.push(Integer.parseInt(token));
            } else {
                //@ operands
                int b = stack.pop();
                int a = stack.pop();
                //@ compute
                if (token.equals("+")) stack.push(a + b);
                else if (token.equals("-")) stack.push(a - b);
                else if (token.equals("*")) stack.push(a * b);
                else stack.push(a / b);
            //@ -
            }
        }
        //@ done
        return stack.pop();
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(evaluate(in.readLine().trim().split(" ")));
    //@ -
    }
}
