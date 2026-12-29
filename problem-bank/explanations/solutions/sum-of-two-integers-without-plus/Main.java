import java.io.*;
import java.util.*;

public class Main {
    static int add(int a, int b) {
        while (b != 0) {
            //@ carry
            int carry = (a & b) << 1;
            //@ add
            a = a ^ b;
            b = carry;
        //@ -
        }
        //@ done
        return a;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int a = Integer.parseInt(in.readLine().trim());
        int b = Integer.parseInt(in.readLine().trim());
        System.out.println(add(a, b));
    //@ -
    }
}
